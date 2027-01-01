"""Unit tests of aieos_bootstrap.base_inputs (TASK-082): the arguments, the contract's subset of YAML, the log's
approval and resume record, the articles, components, interfaces and traced entries, the files and derived paths, the
handoff and budgets, purity and what the module may touch, its docstring and this module's own naming rule. Every Git
answer comes from a stand-in read over objects held in memory; every log is built with eventlog.append; no test runs
Git or writes a file; the source is read with pathlib's read_bytes."""

import ast
import datetime
import hashlib
import json
import pathlib
import random
import unittest
from unittest import mock

from aieos_bootstrap import base_files, base_inputs, conformance, context_compiler, contract_path, eventlog, gitread
from aieos_bootstrap import project_constitution, project_rules, scope_reconcile, writer

HERE = pathlib.Path(__file__).resolve()
ROOT = str(HERE.parents[2])
SRC = HERE.parents[2] / 'src' / 'aieos_bootstrap' / 'base_inputs.py'
TASK = 'TASK-100'
NOW = datetime.datetime(2026, 10, 24, 12, 0, 0, tzinfo=datetime.timezone.utc)

CONTRACT = '''# a header comment
task: TASK-100
contract_version: v1
task_type: implementation
objective: >-
  Read the inputs
  at a commit.
traces_to:
  - docs/specs/s.md#1
  - docs/specs/s.md#2
input_state:
  base_commit: 0000000000000000000000000000000000000000
  depends_on: [TASK-080, TASK-081]
write_set:
  paths:
    - src/aieos_bootstrap/new.py
    - src/aieos_bootstrap/mod.py
read_set:
  paths:
    - docs/specs/s.md
    - docs/missing/**
  interfaces: [aieos_bootstrap.mod.fn, "aieos_bootstrap.mod.other (a note)",
    aieos_bootstrap.t0.run]
acceptance_criteria:
  - AC1: >-
      The first line
      and the second.
  - AC2: >-
      Only one.
capabilities:
  shell: {allow: ["timeout 110 python <a script that
    runs> < /dev/null"]}
risk: high
autonomy:
  budgets: {tokens: 600k, retries: 2}
exit_conditions:
  success: all gates pass AND one
    approval record counts
owner_kept_act: false
'''

CONSTITUTION = '''# The constitution

## 3. Articles

### INV-001 · architecture · The core writes no code
- Rule: one.
- Check: partial.

### INV-002 · architecture · Standard library only
- Rule: two.

## 4. Later
text
'''

FILES = {
    'docs/tasks/TASK-100.yaml': CONTRACT,
    'docs/pre-genesis/constitution.md': CONSTITUTION,
    'docs/specs/s.md': 'the spec\n',
    'docs/specs/derived.md': 'a derived file\n',
    'src/aieos_bootstrap/mod.py': 'def fn():\n    return 1\n',
    'src/aieos_bootstrap/other.py': 'X = 1\n',
}


def raw_tree(text):
    """The cat-file tree bytes of a tree held as its cat-file -p text (TASK-284)."""
    raw = b''
    for line in text.split(b'\n')[:-1]:
        head, name = line.split(b'\t', 1)
        mode, _, oid = head.split(b' ')
        raw += mode.lstrip(b'0') + b' ' + name + b'\x00' + bytes.fromhex(oid.decode('ascii'))
    return raw


def gid(kind, data):
    return hashlib.sha1(b'%s %d\x00' % (kind.encode('ascii'), len(data)) + data, usedforsecurity=False).hexdigest()


def ok(out):
    return {'exit': 0, 'out': out, 'err': b'', 'error': None}


POLICY = scope_reconcile.POLICY_PATH
OWN = {project_rules.POLICY_FILE: 'policy_version: v1\nrisk_rules:\n  - match: { paths: ["main.py", "lib/**"] }\n'
                                  '    risk: medium\nparts: []\n'}


class Git:
    """A stand-in for gitread.run over objects held in memory, ids being Git's own hashes; it counts its calls."""

    def __init__(self, files, extra_entries=None):
        self.objects = {}
        self.calls = []
        self.root = self._tree(self._nest(files), extra_entries or {}, '')
        self.head = self._put('commit', ('tree %s\nauthor A B 1 +0000\ncommitter A B 1 +0000\n\nm\n'
                                         % self.root).encode('ascii'))

    def _put(self, kind, data):
        oid = gid(kind, data)
        self.objects[oid] = (kind, data)
        return oid

    def _nest(self, files):
        tree = {}
        for path, text in files.items():
            node = tree
            names = path.split('/')
            for name in names[:-1]:
                node = node.setdefault(name, {})
            node[names[-1]] = text
        return tree

    def _tree(self, node, extra, at):
        entries = []
        for name, value in node.items():
            here = at + name
            if isinstance(value, dict):
                entries.append(('040000', 'tree', self._tree(value, extra, here + '/'), name))
            else:
                data = value.encode('utf-8') if isinstance(value, str) else value
                entries.append(('100644', 'blob', self._put('blob', data), name))
        for mode, kind, oid, name in extra.get(at, []):
            entries.append((mode, kind, oid, name))
        text = ''.join('%s %s %s\t%s\n' % e for e in entries)
        return self._put('tree', text.encode('utf-8', 'surrogateescape'))

    def _below(self, tree, at):
        """Every path below a tree (TASK-388)."""
        out = []
        for line in self.objects[tree][1].split(b'\n')[:-1]:
            head, name = line.split(b'\t', 1)
            _, kind, oid = head.split(b' ')
            out += self._below(oid.decode('ascii'), at + name + b'/') if kind == b'tree' else [at + name]
        return out

    def __call__(self, repo, args, timeout=30):
        self.calls.append(list(args))
        oid = args[-1]
        if oid not in self.objects:
            return {'exit': 128, 'out': b'', 'err': b'fatal', 'error': None}
        if args[0] == 'rev-parse':
            return ok((oid + '\n').encode('ascii'))
        if args[0] == 'diff-tree':
            # as Git answers where .gitmodules or its configuration says to ignore the submodule sub
            return ok(b''.join(p + b'\x00' for p in self._below(self.root, b'') if p[-4:] != b'/sub'))
        if args[1] == '-t':
            return ok((self.objects[oid][0] + '\n').encode('ascii'))
        if args[1] == 'tree':
            return ok(raw_tree(self.objects[oid][1]))
        return ok(self.objects[oid][1])


def contract_hash(text=CONTRACT):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def resume_record(decision='CONTINUE', **over):
    rec = {'record_id': 'rec-1', 'fact_kind': 'interpretation', 'source_class': 'deterministic_tool_local',
           'recorder': 'the Resume Check (stand-in)', 'subject': TASK, 'decision': decision, 'uncovered': [],
           'state_effect': [], 'contract_hash': contract_hash(), 'contract_version': 'v1',
           'constitution': {'applicable': ['INV-001', 'INV-002'], 'violated': [], 'no_result': []},
           'read_set': {'entries': [{'entry': 'docs/specs/derived.md', 'kind': 'path', 'sources': ['derived']},
                                    {'entry': 'docs/specs/gone.md', 'kind': 'path', 'sources': ['derived']},
                                    {'entry': 'docs/specs/s.md', 'kind': 'path', 'sources': ['declared']}],
                        'estimate': True, 'unresolved': [], 'unanalysed': []}}
    rec.update(over)
    return rec


class Log:
    def __init__(self):
        self.data = b''

    def add(self, event_type, payload, event_id, task_id=TASK):
        r = eventlog.append(self.data, event_type, payload, event_id, NOW, task_id=task_id)
        if r.result != 'appended':
            raise AssertionError(r.findings)
        self.data += r.line
        return r.line

    def repeat(self, line):
        """An ignored duplicate: the same event with the next seq."""
        obj = json.loads(line)
        obj['seq'] = self.data.count(b'\n') + 1
        self.data += json.dumps(obj, sort_keys=True, separators=(',', ':')).encode('utf-8') + b'\n'


def good_log(record=None, approval_hash=None, version='v1'):
    log = Log()
    log.add('task.approved', {'contract_version': version, 'contract_hash': approval_hash or contract_hash(),
                              'approval_record': 'appr-1'}, 'approved-1')
    log.add('decision.execution', record or resume_record(), 'exec-1')
    return log


def call(files=FILES, log=None, git=None, **kw):
    git = git or Git(files)
    data = (log or good_log()).data
    return base_inputs.work_order_inputs(ROOT, git.head, TASK, 's1', data, git, **kw), git


class Base(unittest.TestCase):
    def refused(self, result):
        value, findings = result
        self.assertIsNone(value)
        self.assertIsInstance(findings, list)
        self.assertTrue(findings)
        self.assertTrue(all(isinstance(f, str) for f in findings))
        return findings

    def parse_refused(self, text):
        with self.assertRaises(base_inputs._Stop) as cm:
            base_inputs._parse_contract_text(text)
        return cm.exception.findings


class TASK082AC1Arguments(Base):
    def test_arguments_refused_with_zero_calls(self):
        """TASK-082 AC1: each argument out of form, a str subclass among them, gives findings with zero read calls."""
        class S(str):
            pass
        git = Git(FILES)
        data = good_log().data
        cases = [(5, git.head, TASK, 's1', data), (ROOT, 'x', TASK, 's1', data), (ROOT, git.head, 'T-1', 's1', data),
                 (ROOT, git.head, TASK, 'a b', data), (ROOT, git.head, TASK, 's1', 'text'),
                 (S(ROOT), git.head, TASK, 's1', data), (ROOT, S(git.head), TASK, 's1', data),
                 (ROOT, git.head, S(TASK), 's1', data), (ROOT, git.head, TASK, 's' * 129, data)]
        for args in cases:
            self.refused(base_inputs.work_order_inputs(*args, read=git))
        self.refused(base_inputs.work_order_inputs(ROOT, git.head, TASK, 's1', data, read=5))
        self.assertEqual(git.calls, [])


class TASK082AC2Contract(Base):
    def test_the_forms_parse(self):
        """TASK-082 AC2: the subset's forms parse into strs, lists and dicts, "2" and "false" staying strs."""
        c = base_inputs._parse_contract_text(CONTRACT)
        self.assertEqual(c['objective'], 'Read the inputs at a commit.')
        self.assertEqual(c['input_state']['depends_on'], ['TASK-080', 'TASK-081'])
        self.assertEqual(c['read_set']['interfaces'], ['aieos_bootstrap.mod.fn', 'aieos_bootstrap.mod.other (a note)',
                                                       'aieos_bootstrap.t0.run'])
        self.assertEqual(c['acceptance_criteria'], [{'AC1': 'The first line and the second.'}, {'AC2': 'Only one.'}])
        self.assertEqual(c['capabilities']['shell']['allow'], ['timeout 110 python <a script that runs> < /dev/null'])
        self.assertEqual(c['autonomy']['budgets'], {'tokens': '600k', 'retries': '2'})
        self.assertEqual(c['exit_conditions']['success'], 'all gates pass AND one approval record counts')
        self.assertEqual(c['owner_kept_act'], 'false')

    def test_more_forms(self):
        """TASK-082 AC2: a sequence at its key's indentation, "- >-" items, a multi-line plain item, a multi-line plain
        scalar in a flow list, a continuation starting with "`", and ">-" with a blank and a more-indented line."""
        text = ('a:\n- x\n- y\nb:\n  - >-\n    one\n    two\n  - first\n    `second`\nc: [p q\n  r, s]\n'
                'd: >-\n  l1\n  l2\n\n  l3\n    deeper\n  l4\n')
        c = base_inputs._parse_contract_text(text)
        self.assertEqual(c['a'], ['x', 'y'])
        self.assertEqual(c['b'], ['one two', 'first `second`'])
        self.assertEqual(c['c'], ['p q r', 's'])
        self.assertEqual(c['d'], 'l1 l2\nl3\n  deeper\nl4')

    def test_refused_forms(self):
        """TASK-082 AC2: each refused form gives findings."""
        cases = ['a: b\n' + 'x' * (base_inputs.MAX_CONTRACT_BYTES + 1), '\ufeffa: b\n', 'a: b\r\n', 'a: b\x01\n',
                 'a: b\u2028\n', 'a:\tb\n', 'a: b\na: c\n', 'a: &x b\n', 'a: *x\n', 'a: !t b\n', 'a: |\n  b\n',
                 '---\na: b\n', "a: 'b'\n", 'a: "b\\n"\n', 'a: b #c\n', 'a: b: c\n', 'a: @b\n', 'a: `b\n', 'a:\n',
                 'a: [b] c\n', ' a: b\n', 'a: [b, c\n', 'a: [b {c}]\n', 'a: [b: c]\n', 'a:\n   b: c\n',
                 'a:\n  - x\n    y: z\n  - k: v\n    m: n\n']
        for text in cases:
            self.parse_refused(text)

    def test_depth_bound(self):
        """TASK-082 AC2: nesting over MAX_DEPTH gives findings."""
        with mock.patch.object(base_inputs, 'MAX_DEPTH', 3):
            self.parse_refused('a: [[[[[b]]]]]\n')

    def test_depth_forms(self):
        """TASK-082 AC2: block-map and block-sequence nesting over MAX_DEPTH give findings, and at the real MAX_DEPTH
        a flow and a block nesting 250 deep give findings, not a RecursionError."""
        with mock.patch.object(base_inputs, 'MAX_DEPTH', 3):
            for text in ('a:\n  b:\n    c:\n      d:\n        e: f\n', 'a:\n- k:\n  - k:\n    - x\n'):
                self.assertIn('MAX_DEPTH', ' '.join(self.parse_refused(text)))
        deep_block = ''.join(' ' * (2 * k) + 'k:\n' for k in range(250)) + ' ' * 500 + 'k: v\n'
        for text in ('a: ' + '[' * 250 + 'b' + ']' * 250 + '\n', deep_block):
            self.assertIn('MAX_DEPTH', ' '.join(self.parse_refused(text)))

    def test_fold_breaks(self):
        """TASK-082 AC2: ">-" folds as YAML does: " " between two lines, k line breaks for k empty lines, and one more
        line break next to a more-indented line."""
        cases = [('  l1\n  l2\n', 'l1 l2'), ('  l1\n\n  l2\n', 'l1\nl2'), ('  l1\n\n\n  l2\n', 'l1\n\nl2'),
                 ('  l3\n\n    deeper\n', 'l3\n\n  deeper'), ('  l1\n    b\n\n  c\n', 'l1\n  b\n\nc'),
                 ('  l1\n    l2\n', 'l1\n  l2'), ('  a\n    b\n    c\n  d\n', 'a\n  b\n  c\nd')]
        for body, value in cases:
            self.assertEqual(base_inputs._parse_contract_text('d: >-\n' + body)['d'], value, body)

    def test_characters_and_indicators(self):
        """TASK-082 AC2: each refused character inside a value, and each leading indicator at the start of a plain
        scalar (a map value, a sequence item, a flow item), give their own findings; so do "-" and "- " at a plain
        scalar's start and a sequence item with a second key."""
        for ch in '\ufeff\r\x00\x01\x08\t\x0b\x0c\x1f\x7f\x80\x9f\u2028\u2029':
            self.assertIn('control character', ' '.join(self.parse_refused('a: b%sc\n' % ch)), repr(ch))
        for ch in base_inputs._LEADING:
            for text in ('a: %sb\n' % ch, 'a:\n  - %sb\n' % ch):
                found = ' '.join(self.parse_refused(text))
                if ch not in '[{':
                    self.assertIn('indicator', found, text)
            if ch not in '[]{},':
                self.assertIn('indicator', ' '.join(self.parse_refused('a: [%sb]\n' % ch)), ch)
        for text in ('a: -\n', 'a: - b\n', 'a:\n  - - b\n', 'a:\n  - -\n'):
            self.assertIn('indicator', ' '.join(self.parse_refused(text)), text)
        self.assertIn('more than one key', ' '.join(self.parse_refused('a:\n  - k: v\n    m: n\n')))

    def test_missing_key(self):
        """TASK-082 AC2: a contract without a key context_compiler needs gives findings."""
        text = CONTRACT.replace('traces_to:\n  - docs/specs/s.md#1\n  - docs/specs/s.md#2\n', '')
        files = dict(FILES, **{'docs/tasks/TASK-100.yaml': text})
        log = good_log(resume_record(contract_hash=contract_hash(text)), approval_hash=contract_hash(text))
        self.assertIn('traces_to', ' '.join(self.refused(call(files, log)[0])))


class TASK082AC3Approval(Base):
    def test_hash_and_version(self):
        """TASK-082 AC3: a hash or a contract_version other than the approval's gives findings."""
        self.refused(call(log=good_log(approval_hash='b' * 64))[0])
        self.refused(call(log=good_log(version='v2'))[0])

    def test_no_approval_and_another_task(self):
        """TASK-082 AC3: no task.approved, or only another task's, gives findings."""
        log = Log()
        log.add('decision.execution', resume_record(), 'exec-1')
        self.refused(call(log=log)[0])
        log = Log()
        log.add('task.approved', {'contract_version': 'v1', 'contract_hash': contract_hash(),
                                  'approval_record': 'a'}, 'approved-x', task_id='TASK-101')
        log.add('decision.execution', resume_record(), 'exec-1')
        self.refused(call(log=log)[0])

    def test_bad_log(self):
        """TASK-082 AC3: a log with any check_log finding gives findings."""
        log = good_log()
        log.data += b'not json\n'
        self.refused(call(log=log)[0])

    def test_duplicate_does_not_count(self):
        """TASK-082 AC3: an ignored duplicate placed after a newer line does not change which approval is last."""
        log = Log()
        first = log.add('task.approved', {'contract_version': 'v1', 'contract_hash': 'b' * 64,
                                          'approval_record': 'a1'}, 'approved-1')
        log.add('task.approved', {'contract_version': 'v1', 'contract_hash': contract_hash(),
                                  'approval_record': 'a2'}, 'approved-2')
        log.repeat(first)
        log.add('decision.execution', resume_record(), 'exec-1')
        value, findings = call(log=log)[0]
        self.assertIsNone(findings, findings)


class TASK082AC4Record(Base):
    def test_record_after_approval(self):
        """TASK-082 AC4: a decision.execution before the last task.approved only gives findings."""
        log = Log()
        log.add('decision.execution', resume_record(), 'exec-1')
        log.add('task.approved', {'contract_version': 'v1', 'contract_hash': contract_hash(),
                                  'approval_record': 'a'}, 'approved-1')
        self.refused(call(log=log)[0])

    def test_later_record_supersedes(self):
        """TASK-082 AC4: a later decision.execution supersedes an earlier one."""
        log = good_log()
        log.add('decision.execution', resume_record('REPLAN', record_id='rec-2'), 'exec-2')
        self.refused(call(log=log)[0])
        log = good_log(resume_record('REPLAN'))
        log.add('decision.execution', resume_record(record_id='rec-2'), 'exec-2')
        self.assertIsNone(call(log=log)[0][1])

    def test_decision_and_ties(self):
        """TASK-082 AC4: a decision other than CONTINUE or CONTINUE_WITH, and each tie that differs, give findings."""
        for rec in (resume_record('BLOCKED'), resume_record(contract_hash='c' * 64),
                    resume_record(contract_version='v2')):
            self.refused(call(log=good_log(rec))[0])
        self.assertIsNone(call(log=good_log(resume_record('CONTINUE_WITH')))[0][1])

    def test_subject_tie_direct(self):
        """TASK-082 AC4: a record whose subject differs from the task gives findings (reached by a direct call, since a
        valid log refuses such a record first)."""
        git = Git(FILES)
        state = {'repo': ROOT, 'commit': git.head, 'read': git, 'listings': {}}
        approval = {'contract_version': 'v1', 'contract_hash': contract_hash(), 'approval_record': 'a'}
        with self.assertRaises(base_inputs._Stop) as cm:
            base_inputs._contract(state, TASK, approval, resume_record(subject='TASK-101'))
        self.assertIn('subject', ' '.join(cm.exception.findings))


class TASK082AC5Sources(Base):
    def test_articles(self):
        """TASK-082 AC5: each article's block, its trailing blank lines stripped; a missing or doubled id gives
        findings; an id with regular-expression characters is read as text."""
        value, findings = call()[0]
        self.assertIsNone(findings, findings)
        self.assertEqual(value['articles']['INV-001'],
                         '### INV-001 · architecture · The core writes no code\n- Rule: one.\n- Check: partial.')
        self.assertEqual(value['articles']['INV-002'], '### INV-002 · architecture · Standard library only\n- Rule: two.')
        for applicable in (['INV-00.'], ['INV-003']):
            rec = resume_record(constitution={'applicable': applicable, 'violated': [], 'no_result': []})
            self.refused(call(log=good_log(rec))[0])
        doubled = dict(FILES, **{'docs/pre-genesis/constitution.md': CONSTITUTION + '### INV-001 · x · y\n'})
        self.refused(call(doubled)[0])

    def test_the_articles_of_a_project_s_own_constitution(self):
        """TASK-082 AC5 as TASK-385 AC2 adds to it: with a constitution.yaml each applicable article's lines there are
        given, with the fixed file there too and without it; an id that it does not hold, or a file out of the form,
        gives findings and never the fixed file's block."""
        block = ('  - id: %s\n    category: security\n    rule: "x"\n    check: deterministic\n    severity: blocking')
        own = 'version: v1\nconstitution:\n' + '\n'.join(block % a for a in ('INV-001', 'INV-002', 'INV-003')) + '\n'
        name = project_constitution.CONSTITUTION_FILE
        bare = {path: text for path, text in FILES.items() if path != 'docs/pre-genesis/constitution.md'}
        for files in (FILES, bare):
            value, findings = call(dict(files, **{name: own}))[0]
            self.assertIsNone(findings, findings)
            self.assertEqual(value['articles'], {a: block % a for a in ('INV-001', 'INV-002')})
        found = self.refused(call(dict(FILES, **{name: own.replace('INV-002', 'INV-004')}))[0])
        self.assertEqual(found, ['articles: INV-002 is not in ' + name])
        found = self.refused(call(dict(FILES, **{name: own.replace('blocking', 'high')}))[0])
        self.assertTrue(found[0].startswith(name + ': '), found)
        found = self.refused(call(bare)[0])
        self.assertEqual(len(found), 1)
        self.assertTrue(found[0].startswith('articles: ' + name + ' is missing; '), found)

    def test_components_and_interfaces(self):
        """TASK-082 AC5: one component per module, tags [], one interface per entry."""
        value = call()[0][0]
        self.assertEqual(value['components'], [
            {'id': 'aieos_bootstrap.mod', 'paths': ['src/aieos_bootstrap/mod.py'], 'tags': []},
            {'id': 'aieos_bootstrap.t0', 'paths': ['src/aieos_bootstrap/t0.py'], 'tags': []}])
        self.assertEqual([i['id'] for i in value['interfaces']],
                         ['aieos_bootstrap.mod.fn', 'aieos_bootstrap.mod.other (a note)', 'aieos_bootstrap.t0.run'])

    def contract_with(self, old, new):
        text = CONTRACT.replace(old, new)
        files = dict(FILES, **{'docs/tasks/TASK-100.yaml': text})
        log = good_log(resume_record(contract_hash=contract_hash(text)), approval_hash=contract_hash(text))
        return call(files, log)[0]

    def test_refused_sources(self):
        """TASK-082 AC5: an interface entry out of form or listed twice, a non-empty schemas, an ADR id and a missing
        traced file give findings; adrs is {} and traced holds each entry, the file read whole."""
        self.refused(self.contract_with('aieos_bootstrap.t0.run]', 'other.thing]'))
        self.refused(self.contract_with('aieos_bootstrap.t0.run]', 'aieos_bootstrap.mod.fn]'))
        self.refused(self.contract_with('  interfaces:', '  schemas: [x]\n  interfaces:'))
        self.refused(self.contract_with('  - docs/specs/s.md#2\n', '  - ADR-001\n'))
        self.refused(self.contract_with('  - docs/specs/s.md#2\n', '  - docs/specs/none.md\n'))
        value = call()[0][0]
        self.assertEqual(value['adrs'], {})
        self.assertEqual(value['traced'], {'docs/specs/s.md#1': 'the spec\n', 'docs/specs/s.md#2': 'the spec\n'})

    def test_intent_ids(self):
        """TASK-082 AC5 (TASK-356 AC1 to AC4): a SPEC id of traces_to and an ADR id of intent_versions are read from
        their places at the commit, with the requirement the specification names; a missing or refused file gives
        findings; the inputs compile."""
        req = '---\nid: REQ-1\nversion: v1\ntitle: A rule\n---\n'
        spec = '---\nid: SPEC-1\nversion: v1\ntitle: B\ntraces_to: [REQ-1]\n---\n'
        adr = '---\nid: ADR-2\nversion: v3\ntitle: C\n---\n'
        intent = {'.aieos/intent/requirements/REQ-1.md': req, '.aieos/intent/specs/SPEC-1.md': spec,
                  '.aieos/intent/decisions/ADR-2.md': adr}
        text = CONTRACT.replace('  - docs/specs/s.md#2\n', '  - SPEC-1\n').replace(
            '  depends_on: [TASK-080, TASK-081]\n',
            '  depends_on: [TASK-080, TASK-081]\n  intent_versions:\n    ADR-2: v3\n')
        log = good_log(resume_record(contract_hash=contract_hash(text)), approval_hash=contract_hash(text))
        files = dict(FILES, **intent)
        files['docs/tasks/TASK-100.yaml'] = text
        value, findings = call(files, log)[0]
        self.assertIsNone(findings)
        self.assertEqual(value['traced'], {'docs/specs/s.md#1': 'the spec\n', 'SPEC-1': spec})
        self.assertEqual(value['adrs'], {'ADR-2': adr})
        self.assertIsNone(context_compiler.build_work_order(value)[1])
        for path in intent:
            self.refused(call({k: v for k, v in files.items() if k != path}, log)[0])
            self.refused(call(dict(files, **{path: 'no block\n'}), log)[0])
        value, findings = self.contract_with('  depends_on: [TASK-080, TASK-081]\n',
                                             '  depends_on: [TASK-080, TASK-081]\n  intent_versions:\n    REQ-9: v1\n')
        self.assertIsNone(value)
        self.assertEqual(findings, ['traced: contract: intent_versions names REQ-9, which nothing traces'])

    def test_a_traced_path_into_the_intent_folder_is_refused(self):
        """TASK-082 AC5 (TASK-359 AC4): the compile refuses a traces_to path into the intent folder."""
        value, findings = self.contract_with('  - docs/specs/s.md#2\n', '  - .aieos/intent/specs/SPEC-1.md\n')
        self.assertIsNone(value)
        self.assertEqual(findings, ['traced: contract: traces_to names a file of the intent folder by its path: '
                                    '.aieos/intent/specs/SPEC-1.md'])


class TASK082AC6Files(Base):
    def test_files_and_derived(self):
        """TASK-082 AC6: the matched paths, a missing prefix and a new write_set path giving none, and the derived
        paths present at the commit."""
        value = call()[0][0]
        self.assertEqual(sorted(value['files']), ['docs/specs/derived.md', 'docs/specs/s.md',
                                                  'src/aieos_bootstrap/mod.py'])
        self.assertEqual(value['derived_read_set'], ['docs/specs/derived.md'])

    def test_read_set_form(self):
        """TASK-082 AC6: a record read_set that is not an object with entries in its form gives findings: a bare list
        through the public call (the log's own check refuses it, the line being written by hand), and through a direct
        call of _derived (the module's own check)."""
        for rs in ({'entries': [{'entry': 'a'}]}, {'entries': [{'entry': 5, 'kind': 'path', 'sources': []}]}):
            self.refused(call(log=good_log(resume_record(read_set=rs)))[0])
        log = Log()
        log.add('task.approved', {'contract_version': 'v1', 'contract_hash': contract_hash(),
                                  'approval_record': 'appr-1'}, 'approved-1')
        obj = json.loads(eventlog.append(log.data, 'decision.execution', resume_record(), 'exec-1', NOW,
                                         task_id=TASK).line)
        obj['payload']['read_set'] = [{'entry': 'a', 'kind': 'path', 'sources': ['derived']}]
        log.data += json.dumps(obj, sort_keys=True, separators=(',', ':')).encode('utf-8') + b'\n'
        self.assertIn('read_set', ' '.join(self.refused(call(log=log)[0])))
        git = Git(FILES)
        state = {'repo': ROOT, 'commit': git.head, 'read': git, 'listings': {}}
        bare = resume_record(read_set=[{'entry': 'a', 'kind': 'path', 'sources': ['derived']}])
        with self.assertRaises(base_inputs._Stop) as cm:
            base_inputs._derived(state, bare)
        self.assertIn('read_set', ' '.join(cm.exception.findings))

    def test_other_finding_fails(self):
        """TASK-082 AC6: a listing finding other than "is missing" (a symbolic link under a prefix) fails the call, at
        a commit that holds gov-AIEOS's own policy file."""
        link = gid('blob', b'target')
        git = Git(dict(FILES, **{POLICY: 'x\n'}), {'docs/specs/': [('120000', 'blob', link, 'link')]})
        git.objects[link] = ('blob', b'target')
        self.assertIn('symbolic link', ' '.join(self.refused(call(git=git)[0])))

    def odd(self, files=None):
        """A tree with a link, a submodule and three names out of form."""
        link = gid('blob', b'target')
        entries = {'docs/specs/': [('120000', 'blob', link, 'link'), ('160000', 'commit', 'c' * 40, 'sub')]}
        git = Git(dict(FILES, **{'docs/my page.md': 'x\n', 'docs/"q".md': 'x\n', 'docs/th\u01b0.md': 'x\n'},
                       **(files or {})), entries)
        git.objects[link] = ('blob', b'target')
        return git

    def test_another_project_with_such_entries(self):
        """TASK-082 AC6 as TASK-388 AC1 adds to it: at a commit without that file the same entries
        are paths like any other and stop nothing, a submodule that Git is told to ignore among them; with the file, or
        when the look for it fails, one of them stops the listing. No comparison of trees is asked of Git."""
        git = self.odd()
        value, found = call(git=git)[0]
        self.assertIsNone(found, found)
        paths, found = base_inputs.paths_under(ROOT, git.head, 'docs', git)
        self.assertIsNone(found, found)
        for path in ('docs/specs/link', 'docs/specs/sub', 'docs/my page.md', 'docs/"q".md', 'docs/th\u01b0.md'):
            self.assertIn(path, paths)
        self.assertEqual(paths, sorted(p.decode('utf-8') for p in git._below(git.root, b'') if p[:5] == b'docs/'))
        self.assertEqual([c for c in git.calls if c[0] == 'diff-tree'], [])
        git = self.odd(files={POLICY: 'x\n'})
        self.assertIsNone(base_inputs.paths_under(ROOT, git.head, 'docs', git)[0])
        git = self.odd()
        with mock.patch.object(base_files, 'read_file', mock.Mock(return_value=(None, ['cat-file -p exited with 1']))):
            self.assertIsNone(base_inputs.paths_under(ROOT, git.head, 'docs', git)[0])
        for files in (FILES, dict(FILES, **{POLICY: 'x\n'})):
            git = Git(files)
            self.assertIsNone(base_inputs.paths_under(ROOT, git.head, 'docs', git)[1])
            self.assertEqual([c for c in git.calls if c[0] == 'diff-tree'], [])

    def test_what_the_second_reading_does_not_take(self):
        """TASK-082 AC6 as TASK-388 AC1 adds to it: a prefix that is, or lies under, a link or a submodule is refused;
        any other refusal of the strict listing stands; and beside such an entry a name that is not UTF-8 and a mode
        that fits no file are refused with their own finding, as each bound of base_files is."""
        for prefix in ('docs/specs/link', 'docs/specs/sub', 'docs/specs/sub/x'):
            git = self.odd()
            found = self.refused(base_inputs.paths_under(ROOT, git.head, prefix, git))
            self.assertIn('is a s', found[0])
        blob = gid('blob', b'target')
        for entry, words in (('\udcff.md', 'is a name that is not UTF-8'), ('x.md', 'has the mode 100664')):
            mode = '100664' if entry == 'x.md' else '100644'
            git = Git(dict(FILES, **{'docs/my page.md': 'x\n'}), {'docs/specs/': [(mode, 'blob', blob, entry)]})
            found = self.refused(base_inputs.paths_under(ROOT, git.head, 'docs', git))
            self.assertTrue(len(found) == 1 and words in found[0], found)
        git = self.odd()
        every, found = project_rules.every_file(ROOT, git.head, '', git)
        self.assertIsNone(found, found)
        self.assertEqual(every, (sorted(p.decode('utf-8') for p in git._below(git.root, b'')),
                                 {'docs/specs/link': blob, 'docs/specs/sub': 'c' * 40}))
        for name in ('MAX_PLACES', 'MAX_ENTRIES', 'MAX_DEPTH', 'MAX_TREES', 'MAX_TOTAL_BYTES'):
            with mock.patch.object(base_files, name, 2):
                self.refused(project_rules.every_file(ROOT, git.head, '', git))
        self.refused(project_rules.every_file(ROOT, git.head, '', lambda *a: None))
        for prefix in (3, 0, None, [], 'a' * (base_files.MAX_PATH + 1), 'docs/\udcff'):
            self.assertEqual(self.refused(project_rules.every_file(ROOT, git.head, prefix, git)), [
                'argument: prefix is not a str of UTF-8 of at most MAX_PATH characters'])
        git = self.odd(files={'old copy/th\u01b0/a b.md': 'x\n'})
        for prefix, want in (('old copy', ['old copy/th\u01b0/a b.md']), ('old copy/th\u01b0', [
                'old copy/th\u01b0/a b.md']), ('old copy/gone', []), ('no such', [])):
            self.assertEqual(base_inputs.paths_under(ROOT, git.head, prefix, git), (want, None))
        for prefix in ('docs/', '/docs', 'docs//specs', './docs', 'docs/..', 'old copy/'):
            self.assertIn('argument: prefix has a name out of form',
                          self.refused(base_inputs.paths_under(ROOT, git.head, prefix, git))[0])
        with mock.patch.object(base_files, 'list_paths', mock.Mock(return_value=(None, ['cat-file -p exited with 1']))):
            self.assertEqual(self.refused(base_inputs.paths_under(ROOT, git.head, 'docs', git)),
                             ["listing of 'docs': cat-file -p exited with 1"])

    def test_a_pattern_that_takes_in_such_an_entry(self):
        """TASK-082 AC6 as TASK-388 AC2 adds to it: a Work Order whose read-set takes in a link or a name out of form,
        or can stand for a file below a link or a submodule, is refused, and the finding names the path."""
        for new, name in (('docs/specs/l*', 'docs/specs/link'), ('docs/my*', 'docs/my page.md'),
                          ('docs/*/*/x.md', 'docs/specs/link'), ('docs/*/sub/x.md', 'docs/specs/sub'),
                          ('x.md', 'docs/specs/link'), ('**/x.md', 'docs/specs/link'), ('*.py', 'docs/specs/link'),
                          ('docs/specs/', 'docs/specs/link'), ('docs/**', 'docs/specs/link'),
                          ('old copy/**', 'old copy/a.md'), ('old copy/a.md', 'old copy/a.md')):
            git = self.odd(files={'old copy/a.md': 'x\n'})
            state = {'repo': ROOT, 'commit': git.head, 'read': git, 'listings': {}}
            with self.assertRaises(base_inputs._Stop) as stop:
                base_inputs._files(state, {'write_set': {'paths': []}, 'read_set': {'paths': [new]}}, [])
            self.assertTrue(stop.exception.findings[0].startswith(name + ': '), stop.exception.findings)
        got = base_inputs._files(state, {'write_set': {'paths': ['docs/specs/new.md']}, 'read_set': {'paths': [
            'docs/specs/*.md', 'src/**', 'docs/x/**']}}, [])
        self.assertEqual(sorted(got), sorted(p for p in FILES if p[:4] == 'src/' or p[:11] == 'docs/specs/'))

    def test_a_text_at_the_root_beside_a_link(self):
        """TASK-082 AC5 as TASK-388 AC2 adds to it: in a project that holds a link a text at the root is given when
        traces_to names it, though no read-set entry can name it."""
        text = CONTRACT.replace('  - docs/specs/s.md#2\n', '  - top.md\n')
        git = self.odd(files={'top.md': 'the top\n', 'docs/tasks/TASK-100.yaml': text})
        log = good_log(resume_record(contract_hash=contract_hash(text)), approval_hash=contract_hash(text))
        value, found = call(log=log, git=git)[0]
        self.assertIsNone(found, found)
        self.assertEqual(value['traced']['top.md'], 'the top\n')

    def test_the_links_of_a_commit(self):
        """TASK-082 AC6 as TASK-388 AC2 adds to it: links_at gives each link and submodule with its id, None at a
        commit that holds gov-AIEOS's own policy file, and findings for a listing that is refused."""
        git = self.odd()
        want = {'docs/specs/link': gid('blob', b'target'), 'docs/specs/sub': 'c' * 40}
        self.assertEqual(base_inputs.links_at(ROOT, git.head, git), (want, None))
        git = Git(FILES)
        self.assertEqual(base_inputs.links_at(ROOT, git.head, git), ({}, None))
        with mock.patch.object(base_files, 'MAX_ENTRIES', 2):
            self.refused(base_inputs.links_at(ROOT, git.head, git))
        git = self.odd(files={POLICY: 'x\n'})
        self.assertEqual(base_inputs.links_at(ROOT, git.head, git), (None, None))
        self.refused(base_inputs.links_at(ROOT, 'HEAD', git))

    def test_a_write_path_below_a_submodule_in_other_letters(self):
        """TASK-082 AC6 as TASK-388 AC3 adds to it, a limit shown and not closed (DEF-0254): a write path below a link
        or a submodule is refused; the same path in other letters, which Windows takes for the same, is not."""
        git = self.odd()
        for path, count in (('docs/specs/sub/x.md', 1), ('docs/specs/link/x.md', 1), ('docs/specs/Sub/x.md', 0),
                            ('Docs/specs/link/x.md', 0)):
            self.assertEqual(len(project_rules.not_a_file(ROOT, git.head, [path], git)), count, path)

    def test_a_write_path_at_the_root(self):
        """TASK-082 AC6 as TASK-388 AC2 adds to it: in a project with rules of its own a write path without "/" gives
        the one file at the root, also beside gov-AIEOS's policy file and beside a link; an entry of the read-set that
        is spelt like it, a "*" in its name, and a project without rules of its own give each file, as before."""
        files = dict(FILES, **{'main.py': 'A = 1\n', 'lib/main.py': 'B = 1\n'})
        both, link = ['lib/main.py', 'main.py'], {'docs/': [('160000', 'commit', 'c' * 40, 'sub')]}
        for more, writes, reads, want in ((OWN, ['main.py'], [], ['main.py']), (OWN, ['gone.py'], [], []),
                                          (dict(OWN, **{POLICY: 'x\n'}), ['main.py'], [], ['main.py']),
                                          (OWN, ['main.py'], ['main.py'], both), (OWN, [], ['main.py'], both),
                                          (OWN, ['mai*.py'], [], both), ({}, ['main.py'], [], both),
                                          ({POLICY: 'x\n'}, ['main.py'], [], both)):
            git = Git(dict(files, **more), link if want == ['main.py'] and POLICY not in more else {})
            state = {'repo': ROOT, 'commit': git.head, 'read': git, 'listings': {}}
            got = base_inputs._files(state, {'write_set': {'paths': writes}, 'read_set': {'paths': reads}}, [])
            self.assertEqual(sorted(got), want)

    def test_a_long_list_in_brackets_is_read_once(self):
        """TASK-082 AC2 as TASK-388 AC6 adds to it: a list in brackets over many lines gives the value of the same list
        on one line, a bracket and a line's end inside quotes among them, and the search for its end looks at each of
        its characters once; its value is then read once more (TASK-398 AC6)."""
        items = ['a%d' % k for k in range(300)] + ['"b ] c"', '"d', 'e [ f"', 'g']
        spread = 'x: [%s]\n' % ',\n  '.join(items)
        seen, real = [], base_inputs._open

        def count(text, depth, quoted):
            seen.append(len(text))
            return real(text, depth, quoted)
        with mock.patch.object(base_inputs, '_open', count):
            value = base_inputs._parse_contract_text(spread)
        self.assertEqual(value, base_inputs._parse_contract_text('x: [%s]\n' % ', '.join(items)))
        self.assertEqual((len(value['x']), value['x'][-2]), (303, 'd, e [ f'))
        self.assertLessEqual(sum(seen), len(spread))

    def test_file_refusals(self):
        """TASK-082 AC6: a matched file and a derived file that base_files refuses (not UTF-8) give findings naming the
        path; a text over base_files.MAX_BYTES gives findings naming the path (reached with base_files.read_file
        patched, since read_file refuses such a blob itself: the module's own check)."""
        for path in ('src/aieos_bootstrap/mod.py', 'docs/specs/derived.md'):
            files = dict(FILES, **{path: b'\xff\xfe'})
            self.assertIn(path, ' '.join(self.refused(call(files)[0])))
        real = base_files.read_file

        def big(repo, commit, path, read):
            if path == 'src/aieos_bootstrap/mod.py':
                return {'text': 'x' * (base_files.MAX_BYTES + 1)}, None
            return real(repo, commit, path, read)
        with mock.patch.object(base_files, 'read_file', big):
            found = ' '.join(self.refused(call()[0]))
        self.assertIn('src/aieos_bootstrap/mod.py is over base_files.MAX_BYTES', found)

    def test_bounds(self):
        """TASK-082 AC6: MAX_FILES, MAX_FILE_BYTES and MAX_PATTERNS each give findings when crossed."""
        for name, value in (('MAX_FILES', 2), ('MAX_FILE_BYTES', 10), ('MAX_PATTERNS', 3)):
            with mock.patch.object(base_inputs, name, value):
                self.refused(call()[0])
        self.assertIsNone(call()[0][1])

    def test_read_cache(self):
        """TASK-082 AC6: the read cache asks each fixed form once per call, with a given read and with the default."""
        (value, findings), git = call()
        self.assertIsNone(findings)
        self.assertEqual(len(git.calls), len({tuple(c) for c in git.calls}))
        git = Git(FILES)
        with mock.patch.object(gitread, 'run', git):
            value, findings = base_inputs.work_order_inputs(ROOT, git.head, TASK, 's1', good_log().data)
        self.assertIsNone(findings, findings)
        self.assertEqual(len(git.calls), len({tuple(c) for c in git.calls}))

    def test_files_over_the_budget_are_references(self):
        """TASK-082 AC6, as TASK-329 AC1 sets it: the files budget is 16384 and the other budgets are as before; files
        over it are held as references, the largest first, each with the hash of its text; files within it are held in
        full."""
        self.assertEqual(base_inputs.BUDGETS, {'constitution': 65536, 'components': 32768, 'traced': 262144,
                                               'files': 16384, 'handoff': 32768})
        value = call()[0][0]
        for small, dropped in (('z' * 7000, ['a/big.md']), ('z' * 8000, ['a/big.md', 'a/mid.md'])):
            texts = {'a/big.md': 'x' * 20000, 'a/mid.md': 'y' * 9000, 'a/small.md': small}
            work_order, findings = context_compiler.build_work_order(dict(
                value, files=dict(value['files'], **texts),
                derived_read_set=value['derived_read_set'] + sorted(texts)))
            self.assertIsNone(findings, findings)
            items = {i['ref']: i for layer in work_order['layers'] if layer['name'] == 'files' for i in layer['items']}
            self.assertEqual(sorted(ref for ref, item in items.items() if 'content' not in item), dropped)
            for ref in dropped:
                self.assertEqual(items[ref]['hash'], hashlib.sha256(texts[ref].encode('utf-8')).hexdigest())
            self.assertEqual(items['a/small.md']['content'], small)

    def test_compiles(self):
        """TASK-082 AC6: the value is accepted by context_compiler.build_work_order."""
        value = call()[0][0]
        work_order, findings = context_compiler.build_work_order(value)
        self.assertIsNone(findings, findings)
        self.assertEqual(work_order['task'], TASK)


class TASK082AC7Handoff(Base):
    def test_handoffs(self):
        """TASK-082 AC7: none gives None, exactly one gives {ref, text}, two or more give findings; budgets equal
        BUDGETS."""
        value = call()[0][0]
        self.assertIsNone(value['last_handoff'])
        self.assertEqual(value['budgets'], base_inputs.BUDGETS)
        one = dict(FILES, **{'docs/handoffs/TASK-100-s0.md': 'done\n'})
        self.assertEqual(call(one)[0][0]['last_handoff'], {'ref': 'docs/handoffs/TASK-100-s0.md', 'text': 'done\n'})
        two = dict(one, **{'docs/handoffs/TASK-100-s1.md': 'more\n'})
        self.refused(call(two)[0])
        other = dict(FILES, **{'docs/handoffs/TASK-1000-s0.md': 'x\n'})
        self.assertIsNone(call(other)[0][0]['last_handoff'])
        with mock.patch.object(base_inputs, 'BUDGETS', {'constitution': 1}):
            self.assertEqual(call()[0][0]['budgets'], {'constitution': 1})


STATE = writer.STATE_DIR


def hand_path(session, state=False, task=TASK):
    return '%s/handoffs/%s-%s.md' % (STATE if state else 'docs', task, session)


def claim(session, name='done', n=1, task=TASK, subject=None, ref_session=None):
    return {'record_id': 'mcp-claim/%s-%s-%s-%d' % (task, session, name, n), 'fact_kind': 'claim', 'source_class': 'agent_declared',
            'recorder': 'aieos mcp_server, session ' + session, 'subject': subject or task, 'session': session, 'text': 'an item',
            'refers_to': 'handoffs/%s-%s.md#%s/%d' % (task, ref_session or session, name, n)}


def log_with(*claims, event_task=TASK):
    log = good_log()
    for k, payload in enumerate(claims):
        log.add('record.added', payload, 'claim-%d' % k, task_id=event_task)
    return log


class TASK082AC7HandoffOrder(Base):
    def last(self, files, log=None, git=None):
        result, _ = call(files, log, git)
        return result

    def test_the_newest_claim_wins(self):
        """TASK-082 AC7 (amended by TASK-108): of two files the one whose session has the newest handoff claim is chosen, though the other name sorts later."""
        files = dict(FILES, **{hand_path('sa'): 'from a\n', hand_path('sb'): 'from b\n'})
        value, found = self.last(files, log_with(claim('sb'), claim('sa')))
        self.assertIsNone(found, found)
        self.assertEqual(value['last_handoff'], {'ref': hand_path('sa'), 'text': 'from a\n'})
        value, found = self.last(files, log_with(claim('sa'), claim('sb'), claim('sa', n=2), claim('sb', name='risks')))
        self.assertEqual(value['last_handoff']['ref'], hand_path('sb'))

    def test_two_folders_listed_together(self):
        """TASK-082 AC7 (amended by TASK-108): the state directory's handoffs folder and docs/handoffs are listed together; a state file can be the last."""
        files = dict(FILES, **{hand_path('sa'): 'docs\n', hand_path('sb', state=True): 'state\n'})
        value, found = self.last(files, log_with(claim('sa'), claim('sb')))
        self.assertIsNone(found, found)
        self.assertEqual(value['last_handoff'], {'ref': hand_path('sb', state=True), 'text': 'state\n'})
        value, found = self.last(files, log_with(claim('sb'), claim('sa')))
        self.assertEqual(value['last_handoff']['ref'], hand_path('sa'))

    def test_a_state_file_alone_and_no_file(self):
        """TASK-082 AC7 (amended by TASK-108): one file in the state folder is returned, claims or not; a missing state folder reads as empty."""
        files = dict(FILES, **{hand_path('s0', state=True): 'only\n'})
        value, found = self.last(files)
        self.assertIsNone(found, found)
        self.assertEqual(value['last_handoff'], {'ref': hand_path('s0', state=True), 'text': 'only\n'})
        value, found = self.last(FILES)
        self.assertIsNone(found, found)
        self.assertIsNone(value['last_handoff'])

    def test_the_same_name_in_both_folders(self):
        """TASK-082 AC7 (amended by TASK-108): one task and session in both folders is a finding and neither file is read."""
        files = dict(FILES, **{hand_path('s0'): 'a\n', hand_path('s0', state=True): 'b\n'})
        result, git = call(files, log_with(claim('s0')))
        found = self.refused(result)
        self.assertTrue(any('is in both folders' in f for f in found), found)
        blobs = {gid('blob', b'a\n'), gid('blob', b'b\n')}
        self.assertFalse([c for c in git.calls if c[-1] in blobs], git.calls)

    def test_an_unorderable_choice_is_a_finding(self):
        """TASK-082 AC7 (amended by TASK-108): with two or more files, a file whose session has no handoff claim cannot be ordered: a finding."""
        files = dict(FILES, **{hand_path('sa'): 'a\n', hand_path('sb'): 'b\n'})
        found = self.refused(call(files, log_with(claim('sa')))[0])
        self.assertTrue(any('cannot be told' in f and hand_path('sb') in f for f in found), found)
        found = self.refused(call(files)[0])
        self.assertTrue(any('cannot be told' in f for f in found), found)

    def test_claims_that_do_not_count(self):
        """TASK-082 AC7 (amended by TASK-108): after the losing session's last counted claim, a claim whose refers_to names another session,
        a non-claim, an event of another task and a claim of a session without a file are not counted; a later counted claim is (a claim whose subject
        differs from its event's task is refused by the log itself and is not a case here)."""
        files = dict(FILES, **{hand_path('sa'): 'a\n', hand_path('sb'): 'b\n'})
        log = log_with(claim('sa'), claim('sb'), claim('sa', n=2, ref_session='sb'),
                       dict({k: v for k, v in claim('sa', n=4).items() if k != 'text'}, fact_kind='observation'), claim('sz'))
        log.add('record.added', claim('sa', n=5, subject='TASK-101'), 'claim-other-task', task_id='TASK-101')
        value, found = call(files, log)[0]
        self.assertIsNone(found, found)
        self.assertEqual(value['last_handoff']['ref'], hand_path('sb'))
        log.add('record.added', claim('sa', n=6), 'claim-last')
        value, found = call(files, log)[0]
        self.assertIsNone(found, found)
        self.assertEqual(value['last_handoff']['ref'], hand_path('sa'))

    def test_a_session_part_out_of_form(self):
        """TASK-082 AC7 (amended by TASK-108): a name under the task's head with a session part out of form is a
        finding; a name out of the path-name form is refused by the listing first where gov-AIEOS's policy file is
        (TASK-388); the TASK-1000 head is not the task's."""
        for bad in ('.', '..', 'a+b', 's' * 129):
            files = dict(FILES, **{'docs/handoffs/%s-%s.md' % (TASK, bad): 'x\n'})
            found = self.refused(call(files)[0])
            self.assertTrue(any('the session part is out of form' in f for f in found), (bad, found))
        for more, words in (({}, 'the session part is out of form'), ({POLICY: 'x\n'}, 'out of the path-name form')):
            found = self.refused(call(dict(FILES, **{'docs/handoffs/%s-a b.md' % TASK: 'x\n'}, **more))[0])
            self.assertTrue(any(words in f for f in found), found)
        files = dict(FILES, **{'docs/handoffs/TASK-1000-s0.md': 'x\n', hand_path('s1', state=True, task='TASK-1000'): 'y\n'})
        value, found = call(files)[0]
        self.assertIsNone(found, found)
        self.assertIsNone(value['last_handoff'])

    def test_the_rank_guard(self):
        """TASK-082 AC7 (amended by TASK-108): two sessions with the same rank are a finding (unreachable with real events, shown with a stand-in rank)."""
        files = dict(FILES, **{hand_path('sa'): 'a\n', hand_path('sb'): 'b\n'})
        with mock.patch.object(base_inputs, '_handoff_rank', return_value={'sa': 3, 'sb': 3}):
            found = self.refused(call(files, log_with(claim('sa'), claim('sb')))[0])
        self.assertTrue(any('two handoffs share a rank' in f for f in found), found)

    def test_the_state_directory_is_the_writers(self):
        """TASK-082 AC7 (amended by TASK-108): the state directory the reader lists is the writer's STATE_DIR (the first component of the state candidate)."""
        self.assertEqual(contract_path.candidates(TASK)[0][0], writer.STATE_DIR)

    def test_a_refused_state_listing(self):
        """TASK-082 AC7 (amended by TASK-108): a state handoffs folder that cannot be listed (a symbolic link in it,
        where gov-AIEOS's policy file is; TASK-388) is a refusal, never an empty answer; a link in the place of the
        task's handoff is refused everywhere."""
        blob = gid('blob', FILES['src/aieos_bootstrap/other.py'].encode('utf-8'))
        files = dict(FILES, **{hand_path('s0', state=True): 'x\n'})
        for more, name, words in (({POLICY: 'x\n'}, 'link.md', 'listing of'), ({}, TASK + '-s1.md', 'symbolic link')):
            tree = dict(FILES if name[0] == 'T' else files, **more)
            link = {STATE + '/handoffs/': [('120000', 'blob', blob, name)]}
            git = Git(dict(tree, **{STATE + '/handoffs/keep': 'x\n'}), link)
            found = self.refused(call(tree, git=git)[0])
            self.assertTrue(any(words in f for f in found), found)
        for name, stops in (('handoffs', True), ('other', False)):
            found = call(git=Git(FILES, {'docs/': [('160000', 'commit', 'c' * 40, name)]}))[0][1]
            self.assertEqual(found is not None and found[0].startswith('docs/handoffs: '), stops, found)

    def test_the_call_bounds(self):
        """TASK-082 AC7 (amended by TASK-108): no identical call repeats with a state handoffs folder; the folder adds a bounded number of calls to the docs-only list."""
        base = Git(FILES)
        value, found = call(FILES, git=base)[0]
        self.assertIsNone(found, found)
        files = dict(FILES, **{hand_path('s0', state=True): 'x\n'})
        git = Git(files)
        value, found = call(files, git=git)[0]
        self.assertIsNone(found, found)
        self.assertEqual(len(git.calls), len({tuple(c) for c in git.calls}))
        self.assertLessEqual(len(git.calls) - len(base.calls), 5)

    def test_random_claim_orders_choose_the_newest(self):
        """TASK-082 AC7 (amended by TASK-108): over seeded random orders of the claims of three sessions (each with a file, in either folder), the chosen file is
        the one of the session whose last claim is the newest in the log."""
        rng = random.Random(108)
        names = ['sa', 'sb', 'sc']
        for _ in range(60):
            files = dict(FILES)
            for s in names:
                files[hand_path(s, state=rng.random() < 0.5)] = 'from %s\n' % s
            order = [rng.choice(names) for _ in range(rng.randint(3, 9))]
            order += [s for s in names if s not in order]
            counts, payloads = {}, []
            for s in order:
                counts[s] = counts.get(s, 0) + 1
                payloads.append(claim(s, n=counts[s]))
            last = {s: k for k, s in enumerate(order)}
            value, found = call(files, log_with(*payloads))[0]
            self.assertIsNone(found, (order, found))
            self.assertEqual(value['last_handoff']['text'], 'from %s\n' % max(names, key=lambda s: last[s]), order)


STATE_PATH = '.' + 'aieos' + '/tasks/TASK-100.yaml'
DOCS_PATH = 'docs/tasks/TASK-100.yaml'


def without(files, key):
    return {k: v for k, v in files.items() if k != key}


class TASK107AC2SharedResolution(Base):
    """The six cases of the shared resolution of the contract's path (specification 7 revision 6)."""

    def test_state_only_reads_the_state_contract(self):
        """TASK-082 AC2, extended by TASK-107 AC2: the contract only in the state folder is read, and the answer equals the
        docs-only answer (the base commit aside); no identical call repeats."""
        state_only = dict(without(FILES, DOCS_PATH), **{STATE_PATH: CONTRACT})
        (value, findings), git = call(state_only)
        self.assertIsNone(findings, findings)
        want = dict(call(FILES)[0][0])
        got_value = dict(value)
        self.assertNotEqual(want.pop('base'), got_value.pop('base'))
        self.assertEqual(got_value, want)
        self.assertEqual(len(git.calls), len({tuple(c) for c in git.calls}))
        got, found = base_inputs.contract_at(ROOT, git.head, TASK, git)
        self.assertIsNone(found)
        self.assertEqual(got[1], contract_hash())

    def test_docs_only_is_as_before(self):
        """TASK-082 AC2, extended by TASK-107 AC2: the contract only in docs is read as before, with no identical call
        repeated."""
        (value, findings), git = call(FILES)
        self.assertIsNone(findings, findings)
        self.assertEqual(len(git.calls), len({tuple(c) for c in git.calls}))

    def test_both_folders_is_a_finding_and_nothing_is_read(self):
        """TASK-082 AC2, extended by TASK-107 AC2: the contract in both folders gives the finding "contract: <task> is in
        both folders" and no value, through work_order_inputs and through contract_at."""
        both = dict(FILES, **{STATE_PATH: CONTRACT})
        findings = self.refused(call(both)[0])
        self.assertEqual(findings, ['contract: TASK-100 is in both folders'])
        git = Git(both)
        value, found = base_inputs.contract_at(ROOT, git.head, TASK, git)
        self.assertIsNone(value)
        self.assertEqual(found, ['contract: TASK-100 is in both folders'])

    def test_neither_gives_the_docs_finding(self):
        """TASK-082 AC2, extended by TASK-107 AC2: the contract in neither folder gives the docs candidate's finding exactly
        as before, prefixed by its path."""
        findings = self.refused(call(without(FILES, DOCS_PATH))[0])
        self.assertEqual(findings, ['docs/tasks/TASK-100.yaml: docs/tasks is missing'])

    def test_a_refused_state_side_never_falls_back(self):
        """TASK-082 AC2, extended by TASK-107 AC2: a state folder that is not a tree is a refusal with its own finding,
        whether the docs contract is present or absent, never a fallback to docs."""
        for files in (dict(FILES, **{'.' + 'aieos': 'x\n'}), dict(without(FILES, DOCS_PATH), **{'.' + 'aieos': 'x\n'})):
            findings = self.refused(call(files)[0])
            self.assertEqual(findings, ['%s: %s is a blob, not a tree' % (STATE_PATH, '.' + 'aieos')])

    def test_a_refused_docs_side_is_a_refusal(self):
        """TASK-082 AC2, extended by TASK-107 AC2: a docs tasks folder that is not a tree is a refusal with the docs
        finding, also when the state contract is present (the stated choice of TASK-107), and when both sides are refused
        the state findings come first."""
        refused_docs = dict(without(FILES, DOCS_PATH), **{'docs/tasks': 'x\n'})
        findings = self.refused(call(dict(refused_docs, **{STATE_PATH: CONTRACT}))[0])
        self.assertEqual(findings, ['%s: docs/tasks is a blob, not a tree' % DOCS_PATH])
        findings = self.refused(call(dict(refused_docs, **{'.' + 'aieos': 'x\n'}))[0])
        self.assertEqual(findings, ['%s: %s is a blob, not a tree' % (STATE_PATH, '.' + 'aieos'),
                                    '%s: docs/tasks is a blob, not a tree' % DOCS_PATH])


class TASK082AC8Purity(Base):
    def tree(self):
        return ast.parse(SRC.read_bytes().decode('utf-8'))

    def test_imports_and_names(self):
        """TASK-082 AC8, amended by TASK-107 AC5 and TASK-267: the module imports exactly hashlib, re and base_files,
        contract_path, deferred_touch, gitread, records and resume_check, and uses exactly the names its contract lists
        (contract_path's candidates and decide are the TASK-107 amendment; deferred_touch is TASK-267's,
        project_constitution TASK-385's, project_rules and scope_reconcile TASK-388's)."""
        names = set()
        for n in ast.walk(self.tree()):
            if isinstance(n, ast.Import):
                names |= {a.name for a in n.names}
            elif isinstance(n, ast.ImportFrom):
                names |= {'%s.%s' % (n.module, a.name) for a in n.names}
        self.assertEqual(names, {'hashlib', 're', 'aieos_bootstrap.base_files', 'aieos_bootstrap.contract_path',
                                 'aieos_bootstrap.deferred_touch', 'aieos_bootstrap.gitread', 'aieos_bootstrap.intent_files',
                                 'aieos_bootstrap.project_constitution', 'aieos_bootstrap.project_rules',
                                 'aieos_bootstrap.records', 'aieos_bootstrap.resume_check',
                                 'aieos_bootstrap.scope_reconcile'})
        used = {}
        for n in ast.walk(self.tree()):
            if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in (
                    'base_files', 'contract_path', 'deferred_touch', 'gitread', 'records', 'resume_check'):
                used.setdefault(n.value.id, set()).add(n.attr)
        self.assertEqual(used, {'base_files': {'read_file', 'list_paths', 'MAX_BYTES'},
                                'contract_path': {'candidates', 'decide'}, 'deferred_touch': {'touched'},
                                'gitread': {'run'}, 'records': {'check_log'},
                                'resume_check': {'matches', 'meet', 'entry_patterns'}})

    def test_refused_names_and_strings(self):
        """TASK-082 AC8: no refused name, call, string or handler."""
        tree = self.tree()
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        self.assertFalse(names & {'compile', 'open', 'exec', 'eval', '__import__', '__builtins__', 'subprocess', 'os'})
        attrs = {n.func.attr for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}
        self.assertFalse(attrs & {'open', 'connect', 'read_text', 'read_bytes', 'listdir', 'scandir', 'stat', 'walk'})
        strings = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
        self.assertFalse(any(('.' + 'aieos') in s for s in strings))
        self.assertFalse(set(strings) & {'valid', 'accepted', 'approved'})
        raw = SRC.read_bytes()
        self.assertNotIn(('ben' + 'ch/').encode('ascii'), raw)
        for d in (conformance.FIXTURE_DIR, conformance.RC_FIXTURE_DIR, conformance.RISK_FIXTURE_DIR,
                  conformance.CB_FIXTURE_DIR):
            self.assertNotIn(d.rsplit('/', 1)[1].encode('ascii'), raw)
        for n in ast.walk(tree):
            if isinstance(n, ast.ExceptHandler):
                self.assertFalse(all(isinstance(s, (ast.Pass, ast.Continue)) for s in n.body))

    def test_no_open_clock_or_environment(self):
        """TASK-082 AC8: no open, no clock, no environment read; every Git call goes through read."""
        git = Git(FILES)
        data = good_log().data
        with mock.patch('builtins.open', side_effect=AssertionError('open')), \
                mock.patch('time.time', side_effect=AssertionError('time')), \
                mock.patch('os.getenv', side_effect=AssertionError('getenv')), \
                mock.patch.object(gitread, 'run', side_effect=AssertionError('run')):
            value, findings = base_inputs.work_order_inputs(ROOT, git.head, TASK, 's1', data, git)
        self.assertIsNone(findings, findings)

    def test_never_raises(self):
        """TASK-082 AC8: a read that raises, and one that raises RecursionError, give findings."""
        git = Git(FILES)
        data = good_log().data
        for exc in (RuntimeError('x'), RecursionError('deep'), MemoryError()):
            def bad(repo, args, timeout=30, exc=exc):
                raise exc
            self.refused(base_inputs.work_order_inputs(ROOT, git.head, TASK, 's1', data, bad))
        with mock.patch.object(base_inputs, '_inputs', side_effect=RecursionError('deep')):
            self.refused(base_inputs.work_order_inputs(ROOT, git.head, TASK, 's1', data, git))


PHRASES = ['reads through base_files only', 'read is injectable', 'the commit is an argument', 'never raises',
           'writes nothing', 'the log is a value', 'fails closed', "this task's choice"]


class TASK082AC11Docstring(Base):
    def test_docstring_phrases(self):
        """TASK-082 AC11: the module docstring holds the contract's phrases, whitespace read as single spaces."""
        doc = ' '.join(ast.get_docstring(ast.parse(SRC.read_bytes().decode('utf-8'))).split())
        for phrase in PHRASES:
            self.assertIn(phrase, doc)

    def test_naming(self):
        """TASK-082 AC11: every test of this module names "TASK-082 ACn" at the start of its docstring."""
        classes = [v for v in globals().values() if isinstance(v, type) and issubclass(v, unittest.TestCase)
                   and v.__module__ == __name__]
        self.assertGreater(len(classes), 5)
        for cls in classes:
            for name in unittest.TestLoader().getTestCaseNames(cls):
                self.assertRegex(getattr(cls, name).__doc__ or '', r'^TASK-082 AC\d+', name)


class TASK348UnfiledHandoffs(Base):
    def found(self, files, log):
        git = Git(files)
        return base_inputs.unfiled_handoffs(ROOT, git.head, TASK, log.data, git)

    def test_a_claim_with_no_file_at_the_base(self):
        """TASK-082 AC7 (TASK-348 AC3): one finding per session whose handoff claim is in the log and whose file is in neither folder;
        none for a session whose file is in either folder, for another task or for a log with no handoff claim."""
        log = log_with(claim('sa'), claim('sa', n=2), claim('sb'), claim('sc'), claim('sd', ref_session='zz'))
        files = dict(FILES, **{hand_path('sb', state=True): 'b\n', hand_path('sc'): 'c\n'})
        self.assertEqual(self.found(files, log), ['handoff: session sa has a handoff in the log and no file at the base'])
        self.assertEqual(self.found(FILES, good_log()), [])
        self.assertEqual(self.found(FILES, log_with(claim('sa', task='TASK-999'), event_task='TASK-999')), [])

    def test_the_bound_and_a_log_that_cannot_be_read(self):
        """TASK-082 AC7 (TASK-348 AC4): the first 20 sessions and then a count; a log with findings gives a finding and no raise."""
        log = log_with(*[claim('s%02d' % k) for k in range(23)])
        got = self.found(FILES, log)
        self.assertEqual(len(got), 21)
        self.assertEqual(got[-1], 'handoff: 3 more sessions have no handoff file at the base')
        self.assertEqual(got[:20], ['handoff: session s%02d has a handoff in the log and no file at the base' % k
                                    for k in range(20)])
        got = base_inputs.unfiled_handoffs(ROOT, Git(FILES).head, TASK, b'not a log\n', Git(FILES))
        self.assertTrue(got and all(f.startswith('handoff: the handoffs of the log cannot be checked: ') for f in got), got)
        got = base_inputs.unfiled_handoffs(ROOT, Git(FILES).head, TASK, b'not a log\n' * 30, Git(FILES))
        self.assertEqual(len(got), 20)
        unread = {'exit': 1, 'out': b'', 'err': b'no', 'error': None}
        for read in (lambda *a, **k: unread, lambda *a, **k: 1 / 0):
            got = base_inputs.unfiled_handoffs(ROOT, Git(FILES).head, TASK, good_log().data, read)
            self.assertTrue(got and all(f.startswith('handoff: the handoffs of the log cannot be checked: ') for f in got), got)

if __name__ == '__main__':
    unittest.main()
