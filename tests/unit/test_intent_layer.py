"""Unit tests of the intent items of the Work Order (TASK-254; DEF-0145): base_inputs reads, from the log, the intent
claims of the ids that the contract's objective names, and context_compiler puts one item per id in layer 3. Every Git
answer comes from a stand-in read over objects held in memory; every log is built with eventlog.append; no test runs
Git or writes a file."""

import datetime
import hashlib
import json
import pathlib
import unittest

from aieos_bootstrap import base_inputs, context_compiler, eventlog

ROOT = str(pathlib.Path(__file__).resolve().parents[2])
TASK = 'TASK-100'
NOW = datetime.datetime(2026, 12, 8, 12, 0, 0, tzinfo=datetime.timezone.utc)
LAYERS = ('constitution', 'components', 'traced', 'files', 'handoff')
OBJECTIVE = 'Make the change that intent INT-002 states.'
CONTRACT = '''task: TASK-100
contract_version: v1
objective: >-
  %s
traces_to:
  - docs/specs/s.md#1
write_set:
  paths:
    - src/aieos_bootstrap/mod.py
read_set:
  paths:
    - docs/specs/s.md
acceptance_criteria:
  - AC1: >-
      %s
'''
FILES = {
    'docs/pre-genesis/constitution.md': '# C\n\n## 3. Articles\n\n### INV-001 · architecture · One\n- Rule: one.\n',
    'docs/specs/s.md': 'the spec\n',
    'src/aieos_bootstrap/mod.py': 'X = 1\n',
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


class Git:
    """A stand-in for gitread.run over objects held in memory, ids being Git's own hashes."""

    def __init__(self, files):
        tree = {}
        for path, text in files.items():
            node = tree
            names = path.split('/')
            for name in names[:-1]:
                node = node.setdefault(name, {})
            node[names[-1]] = text
        self.objects = {}
        root = self._tree(tree)
        self.head = self._put('commit', ('tree %s\nauthor A B 1 +0000\ncommitter A B 1 +0000\n\nm\n'
                                         % root).encode('ascii'))

    def _put(self, kind, data):
        oid = gid(kind, data)
        self.objects[oid] = (kind, data)
        return oid

    def _tree(self, node):
        entries = []
        for name, value in node.items():
            if isinstance(value, dict):
                entries.append(('040000', 'tree', self._tree(value), name))
            else:
                entries.append(('100644', 'blob', self._put('blob', value.encode('utf-8')), name))
        return self._put('tree', ''.join('%s %s %s\t%s\n' % e for e in entries).encode('utf-8'))

    def __call__(self, repo, args, timeout=30):
        oid = args[-1]
        if oid not in self.objects:
            return {'exit': 128, 'out': b'', 'err': b'fatal', 'error': None}
        if args[0] == 'rev-parse':
            out = (oid + '\n').encode('ascii')
        elif args[1] == '-t':
            out = (self.objects[oid][0] + '\n').encode('ascii')
        elif args[1] == 'tree':
            out = raw_tree(self.objects[oid][1])
        else:
            out = self.objects[oid][1]
        return {'exit': 0, 'out': out, 'err': b'', 'error': None}


def claim(subject='INT-002', text='change line 7', recorder='the owner', source_class='human_authority', **over):
    out = {'record_id': 'intent/%s/%s/%s' % (subject, recorder, text), 'fact_kind': 'claim',
           'source_class': source_class, 'recorder': recorder, 'subject': subject, 'evidence_type': 'intent',
           'text': text}
    out.update(over)
    return out


def run(claims=(), objective=OBJECTIVE, criterion='Only one.', repeat=False):
    """work_order_inputs over a repository holding the contract and a log holding its approval, its resume record and
    the given records."""
    contract = CONTRACT % (objective, criterion)
    digest = hashlib.sha256(contract.encode('utf-8')).hexdigest()
    record = {'record_id': 'rec-1', 'fact_kind': 'interpretation', 'source_class': 'deterministic_tool_local',
              'recorder': 'the Resume Check (stand-in)', 'subject': TASK, 'decision': 'CONTINUE', 'uncovered': [],
              'state_effect': [], 'contract_hash': digest, 'contract_version': 'v1',
              'constitution': {'applicable': ['INV-001'], 'violated': [], 'no_result': []},
              'read_set': {'entries': [], 'estimate': True, 'unresolved': [], 'unanalysed': []}}
    log = b''

    def add(event_type, payload, event_id, task_id):
        r = eventlog.append(log, event_type, payload, event_id, NOW, task_id=task_id)
        if r.result != 'appended':
            raise AssertionError(r.findings)
        return r.line

    log += add('task.approved', {'contract_version': 'v1', 'contract_hash': digest, 'approval_record': 'appr-1'},
               'approved-1', TASK)
    log += add('decision.execution', record, 'exec-1', TASK)
    for k, payload in enumerate(claims):
        line = add('record.added', payload, 'intent-%d' % k, None)
        log += line
        if repeat:
            again = json.loads(line)
            again['seq'] = log.count(b'\n') + 1
            log += json.dumps(again, sort_keys=True, separators=(',', ':')).encode('utf-8') + b'\n'
    git = Git(dict(FILES, **{'docs/tasks/TASK-100.yaml': contract}))
    return base_inputs.work_order_inputs(ROOT, git.head, TASK, 's1', log, git)


def inputs(objective):
    """Small well-formed inputs of build_work_order with the given objective and no intents key."""
    contract = {'task': 'TASK-900', 'contract_version': 'v1', 'objective': objective, 'traces_to': [],
                'write_set': {'paths': ['src/a.py']}, 'read_set': {'paths': []},
                'acceptance_criteria': [{'AC1': 'first'}]}
    return {
        'task': 'TASK-900', 'session_id': 's-1', 'base': 'a' * 40, 'contract': contract, 'contract_hash': 'b' * 64,
        'resume_record': {'decision': 'CONTINUE', 'subject': 'TASK-900', 'contract_hash': 'b' * 64,
                          'contract_version': 'v1',
                          'constitution': {'applicable': [], 'violated': [], 'no_result': []}},
        'articles': {}, 'components': [], 'interfaces': [], 'adrs': {}, 'traced': {}, 'files': {'src/a.py': 'a'},
        'derived_read_set': [], 'last_handoff': None, 'budgets': {name: 100000 for name in LAYERS}}


def traced(work_order):
    return [x for x in work_order['layers'] if x['name'] == 'traced'][0]['items']


class TASK254AC1Reader(unittest.TestCase):
    def test_the_claim_of_a_named_id_is_read(self):
        """TASK-254 AC1: the claim of an id the objective names is given with its class, recorder and text; claims of
        other ids and of other kinds are left out."""
        others = [claim(evidence_type='note', record_id='r-note'),
                  claim(fact_kind='interpretation', record_id='r-interpretation')]
        for other in others:
            del other['text']
        value, found = run([claim(), claim('INT-003', 'other')] + others)
        self.assertIsNone(found, found)
        self.assertEqual(value['intents'],
                         {'INT-002': {'source_class': 'human_authority', 'recorder': 'the owner',
                                      'text': 'change line 7'}})

    def test_no_id_in_the_objective_gives_none(self):
        """TASK-254 AC1: with no id in the objective the intents are empty, whatever the log holds or the criteria
        name."""
        value, found = run([claim()], objective='Read the inputs.', criterion='As INT-002 states.')
        self.assertIsNone(found, found)
        self.assertEqual(value['intents'], {})

    def test_an_id_with_no_claim_is_refused(self):
        """TASK-254 AC1: an id the objective names with no intent claim gives findings and no inputs."""
        value, found = run([claim('INT-003')])
        self.assertIsNone(value)
        self.assertEqual(found, ['intents: the log holds 0 differing intent claims of INT-002, not one'])

    def test_claims_that_differ_are_refused(self):
        """TASK-254 AC1: claims of one id that differ in the text, the recorder or the source class give findings."""
        for other in (claim(text='change line 8'), claim(recorder='another'), claim(source_class='agent_declared')):
            other['record_id'] += '/second'
            value, found = run([claim(), other])
            self.assertIsNone(value)
            self.assertEqual(found, ['intents: the log holds 2 differing intent claims of INT-002, not one'])

    def test_claims_that_agree_and_duplicate_lines_give_one(self):
        """TASK-254 AC1: two claims of one id with the same three values, and ignored duplicate lines, give one
        entry."""
        second = claim()
        second['record_id'] += '/second'
        value, found = run([claim(), second], repeat=True)
        self.assertIsNone(found, found)
        self.assertEqual(list(value['intents']), ['INT-002'])

    def test_a_claim_without_a_text_is_refused(self):
        """TASK-254 AC1: an intent claim of a named id that holds no text gives findings."""
        bare = claim()
        del bare['text']
        value, found = run([bare])
        self.assertIsNone(value)
        self.assertEqual(found, ['intents: a claim of INT-002 lacks a str source_class, recorder or text'])


class TASK254AC2Compiler(unittest.TestCase):
    def given(self, objective='make INT-002 and INT-010 so'):
        inp = inputs(objective)
        inp['intents'] = {i: {'source_class': 'human_authority', 'recorder': 'r', 'text': 'text of ' + i}
                          for i in ('INT-002', 'INT-010')}
        return inp

    def test_one_item_per_intent_in_layer_three(self):
        """TASK-254 AC2: each intent is an item "intent:<id>" of layer 3 whose content shows the claim."""
        wo, found = context_compiler.build_work_order(self.given())
        self.assertIsNone(found, found)
        items = {i['ref']: i['content'] for i in traced(wo)}
        self.assertEqual(json.loads(items['intent:INT-002']),
                         {'intent': 'INT-002', 'source_class': 'human_authority', 'recorder': 'r',
                          'text': 'text of INT-002'})
        self.assertIn('intent:INT-010', items)

    def test_intents_must_match_the_objective(self):
        """TASK-254 AC2: an id named and not given, one given and not named, and an entry out of form give findings."""
        missing = self.given()
        del missing['intents']['INT-010']
        extra = self.given('make INT-002 so')
        shape = self.given()
        shape['intents']['INT-002'] = {'text': 't'}
        number = self.given()
        number['intents']['INT-002']['text'] = 5
        for inp in (missing, extra, shape, number):
            wo, found = context_compiler.build_work_order(inp)
            self.assertIsNone(wo)
            self.assertTrue(found[0].startswith('intents is not '), found)

    def test_the_key_may_be_absent(self):
        """TASK-254 AC2: inputs without intents give the Work Order of empty intents, and findings when the objective
        names an id."""
        wo, found = context_compiler.build_work_order(inputs('an objective'))
        self.assertIsNone(found, found)
        self.assertEqual(context_compiler.build_work_order(dict(inputs('an objective'), intents={}))[0], wo)
        wo, found = context_compiler.build_work_order(inputs('make INT-002 so'))
        self.assertIsNone(wo)
        self.assertTrue(found[0].startswith('intents is not '), found)

    def test_from_the_log_to_the_work_order(self):
        """TASK-254 AC2: the inputs read from a log compile into a Work Order that carries the intent's text."""
        value, found = run([claim()])
        self.assertIsNone(found, found)
        wo, found = context_compiler.build_work_order(value)
        self.assertIsNone(found, found)
        self.assertIn('change line 7', [i for i in traced(wo) if i['ref'] == 'intent:INT-002'][0]['content'])

    def test_the_budget_may_make_it_a_reference(self):
        """TASK-254 AC2: over the layer's budget an intent item is a reference that keeps its hash."""
        full = {i['ref']: i['hash'] for i in traced(context_compiler.build_work_order(self.given())[0])}
        inp = self.given()
        inp['budgets']['traced'] = 1
        wo, found = context_compiler.build_work_order(inp)
        self.assertIsNone(found, found)
        item = [i for i in traced(wo) if i['ref'] == 'intent:INT-002'][0]
        self.assertEqual(item, {'ref': 'intent:INT-002', 'hash': full['intent:INT-002']})


class TASK254AC3Pattern(unittest.TestCase):
    def test_both_modules_find_the_same_ids(self):
        """TASK-254 AC3: the reader and the compiler use the same pattern for an intent id."""
        self.assertEqual(base_inputs._INTENT.pattern, context_compiler._INTENT.pattern)
        self.assertEqual(base_inputs._INTENT.findall('INT-1, (INT-002) INT- XINT-3 INT-4a int-5'), ['INT-1', 'INT-002'])


if __name__ == '__main__':
    unittest.main()
