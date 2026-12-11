"""Unit tests of the touch of deferred items (task TASK-267; DEF-0158; specification 7 revision 27 section 3,
specification 6 revision 11 section 5): deferred_touch.touched over events made up for the test, the form and the tie of
the field deferred_items in context_compiler, and the key that base_inputs gives. Every Git answer comes from a
stand-in read over objects held in memory; every log is built with eventlog.append; no test runs Git or writes a
file."""

import ast
import datetime
import hashlib
import json
import pathlib
import unittest
from unittest import mock

from aieos_bootstrap import base_inputs, context_compiler, deferred_items, deferred_touch, eventlog

ROOT = str(pathlib.Path(__file__).resolve().parents[2])
TASK = 'TASK-100'
NOW = datetime.datetime(2026, 12, 9, 12, 0, 0, tzinfo=datetime.timezone.utc)
LAYERS = ('constitution', 'components', 'traced', 'files', 'handoff')
CONTRACT = '''task: TASK-100
contract_version: v1
objective: >-
  Make the change.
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
      Only one.
'''
FILES = {
    'docs/pre-genesis/constitution.md': '# C\n\n## 3. Articles\n\n### INV-001 · architecture · One\n- Rule: one.\n',
    'docs/specs/s.md': 'the spec\n',
    'src/aieos_bootstrap/mod.py': 'X = 1\n',
}
MOD = 'src/aieos_bootstrap/mod.py'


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


def record(item, end, value, **kw):
    r = {'record_id': 'deferred-%s-%s' % (item, end), 'fact_kind': 'claim', 'source_class': 'agent_declared',
         'recorder': 'the core, made up', 'subject': item, 'deferred_item': value}
    r.update(kw)
    return r


def opening(item='DEF-1', paths=(MOD,), blocking=False, title='t', resolve='M8'):
    value = {'action': 'opened', 'title': title, 'why': 'w', 'resume_when': 'r', 'resolve_in': resolve,
             'blocks_release': blocking, 'paths': list(paths)}
    return record(item, 'opened', value)


def limit(item='DEF-1', paths=(MOD,)):
    return record(item, 'opened', {'action': 'accepted_limit', 'title': 't', 'why': 'w', 'task': 'TASK-1',
                                   'paths': list(paths)})


def drop(item='DEF-1'):
    return record(item, 'ended', {'action': 'dropped', 'why': 'w'})


def closing(item='DEF-1'):
    return record(item, 'ended', {'action': 'closed', 'evidence': 'proof'}, commit='c' * 40)


def proof():
    return {'record_id': 'proof', 'fact_kind': 'observation', 'source_class': 'deterministic_tool_external_ci',
            'recorder': 'ci, made up', 'subject': 'TASK-1', 'outcome': 'pass', 'commit': 'c' * 40}


def events(*payloads):
    return [{'event_id': 'e-%d' % n, 'type': 'record.added', 'payload': p} for n, p in enumerate(payloads, 1)]


def listed(found):
    return [(x['id'], x['paths']) for x in found]


class TASK267Touched(unittest.TestCase):
    def test_no_item_gives_an_empty_list(self):
        """TASK-267 AC1: a log with no deferred item, or with no event, gives []."""
        self.assertEqual(deferred_touch.touched([], [MOD]), [])
        self.assertEqual(deferred_touch.touched(events(proof()), [MOD]), [])

    def test_an_open_item_with_a_met_path_is_listed(self):
        """TASK-267 AC1: an open item one of whose paths meets a pattern is listed with the five keys and only the paths
        that met a pattern, in the opening's order; an open item that blocks no release is listed too."""
        found = deferred_touch.touched(
            events(opening('DEF-1', ['src/other.py', MOD, 'src/aieos_bootstrap/mod2.py'], blocking=True, title='T1',
                           resolve='TASK-9')), [MOD, 'src/aieos_bootstrap/mod2.py'])
        self.assertEqual(found, [{'id': 'DEF-1', 'title': 'T1', 'resolve_in': 'TASK-9', 'blocks_release': True,
                                  'paths': [MOD, 'src/aieos_bootstrap/mod2.py']}])
        found = deferred_touch.touched(events(opening('DEF-2', [MOD], blocking=False)), [MOD])
        self.assertEqual([x['blocks_release'] for x in found], [False])

    def test_an_untouched_item_is_not_listed(self):
        """TASK-267 AC1: an item no path of which meets a pattern is not listed."""
        self.assertEqual(deferred_touch.touched(events(opening('DEF-1', ['docs/x.md'])), [MOD]), [])

    def test_closed_dropped_and_accepted_limit_items_are_not_listed(self):
        """TASK-267 AC1: a closed item, a dropped item and an accepted limit are never touched, whatever their paths."""
        found = deferred_touch.touched(events(
            opening('DEF-1'), proof(), closing('DEF-1'), opening('DEF-2'), drop('DEF-2'), limit('DEF-3'),
            opening('DEF-4')), [MOD])
        self.assertEqual(listed(found), [('DEF-4', [MOD])])

    def test_an_item_with_no_path_is_never_touched(self):
        """TASK-267 AC1: an open item whose paths is empty is never touched, even by the pattern **."""
        self.assertEqual(deferred_touch.touched(events(opening('DEF-1', [])), ['**']), [])

    def test_the_pattern_rules_of_resume_check(self):
        """TASK-267 AC1: an item path ** meets every pattern, so it touches a task with a write set and none with an
        empty one; a pattern that names a folder without /** meets only that exact path; a pattern with /** meets the
        files under it."""
        self.assertEqual(listed(deferred_touch.touched(events(opening('DEF-1', ['**'])), [MOD])), [('DEF-1', ['**'])])
        self.assertEqual(deferred_touch.touched(events(opening('DEF-1', ['**'])), []), [])
        self.assertEqual(deferred_touch.touched(events(opening('DEF-1', [MOD])), ['src/aieos_bootstrap']), [])
        self.assertEqual(listed(deferred_touch.touched(events(opening('DEF-1', [MOD])), ['src/aieos_bootstrap/**'])),
                         [('DEF-1', [MOD])])

    def test_the_items_come_in_the_log_order_of_the_openings(self):
        """TASK-267 AC1: two touched items are listed in the log's order of their openings; an item opened after
        another still counts, as the log is read whole."""
        found = deferred_touch.touched(events(opening('DEF-9'), opening('DEF-2'), proof()), [MOD])
        self.assertEqual([x['id'] for x in found], ['DEF-9', 'DEF-2'])

    def test_patterns_that_are_not_a_list_of_strs_raise(self):
        """TASK-267 AC1: patterns that are not a list of strs raise ValueError (a bad contract is a finding)."""
        for bad in (None, 'src/a.py', ('src/a.py',), [MOD, 1], [None]):
            with self.assertRaises(ValueError, msg=repr(bad)):
                deferred_touch.touched(events(opening()), bad)

    def test_paths_that_are_not_a_list_of_non_empty_strs_raise(self):
        """TASK-267 AC1: the paths of an open item that are not a list of non-empty strs raise ValueError: resume_check
        takes a non-str for a path that meets everything, so it must not be read as a touch."""
        for bad in (None, 'src/a.py', [1], [''], [MOD, None]):
            answer = {'items': {'DEF-1': {'state': 'open', 'opening': {
                'action': 'opened', 'title': 't', 'resolve_in': 'M8', 'blocks_release': False, 'paths': bad}}},
                      'counts': {}, 'findings': []}
            with mock.patch.object(deferred_items, 'read_items', return_value=answer):
                with self.assertRaises(ValueError, msg=repr(bad)):
                    deferred_touch.touched([], [MOD])


def inputs(items=None, **over):
    """Small well-formed inputs of build_work_order whose write set is src/a.py, with the given deferred_items key when
    it is not None."""
    contract = {'task': 'TASK-900', 'contract_version': 'v1', 'objective': 'Do it.', 'traces_to': [],
                'write_set': {'paths': ['src/a.py']}, 'read_set': {'paths': []},
                'acceptance_criteria': [{'AC1': 'first'}]}
    out = {
        'task': 'TASK-900', 'session_id': 's-1', 'base': 'a' * 40, 'contract': contract, 'contract_hash': 'b' * 64,
        'resume_record': {'decision': 'CONTINUE', 'subject': 'TASK-900', 'contract_hash': 'b' * 64,
                          'contract_version': 'v1',
                          'constitution': {'applicable': [], 'violated': [], 'no_result': []}},
        'articles': {}, 'components': [], 'interfaces': [], 'adrs': {}, 'traced': {}, 'files': {'src/a.py': 'a'},
        'derived_read_set': [], 'last_handoff': None, 'budgets': {name: 100000 for name in LAYERS}}
    if items is not None:
        out['deferred_items'] = items
    out.update(over)
    return out


def item(**over):
    out = {'id': 'DEF-1', 'title': 't', 'resolve_in': 'M8', 'blocks_release': False, 'paths': ['src/a.py']}
    out.update(over)
    return out


class TASK267Field(unittest.TestCase):
    def test_no_item_leaves_the_work_order_as_it_was(self):
        """TASK-267 AC2: with no key, an empty list and a key given as [], the Work Order is the same object with the
        same work_order_hash, and holds no key deferred_items."""
        plain, found = context_compiler.build_work_order(inputs())
        self.assertIsNone(found, found)
        again, found = context_compiler.build_work_order(inputs([]))
        self.assertIsNone(found, found)
        self.assertEqual(plain, again)
        self.assertNotIn('deferred_items', plain)
        self.assertEqual(sorted(plain), ['base', 'contract', 'contract_hash', 'contract_version', 'decision', 'layers',
                                         'session_id', 'task', 'work_order_hash'])

    def test_the_field_is_part_of_the_hash(self):
        """TASK-267 AC2: a given list is carried as the key deferred_items, before the hash, which covers it."""
        plain, _ = context_compiler.build_work_order(inputs())
        wo, found = context_compiler.build_work_order(inputs([item(), item(id='DEF-2', blocks_release=True)]))
        self.assertIsNone(found, found)
        self.assertEqual(wo['deferred_items'], [item(), item(id='DEF-2', blocks_release=True)])
        self.assertNotEqual(wo['work_order_hash'], plain['work_order_hash'])
        body = {k: v for k, v in wo.items() if k != 'work_order_hash'}
        text = json.dumps(body, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False)
        self.assertEqual(wo['work_order_hash'], hashlib.sha256(text.encode('utf-8')).hexdigest())

    def test_a_malformed_field_gives_a_finding_and_no_work_order(self):
        """TASK-267 AC2: a field that is not a list of exactly {id, title, resolve_in, blocks_release, paths}, with the
        forms of specification 6 revision 11, gives a finding and no Work Order; TASK-282 AC2 (DEF-0201): the finding
        is the shape finding, or for an id given twice the finding that says so, and nothing else."""
        extra = item()
        extra['why'] = 'w'
        missing = item()
        del missing['title']
        bad = [None, 'DEF-1', {}, [None], [extra], [missing], [item(id='DEF-')], [item(id='def-1')], [item(id=1)],
               [item(title='')], [item(resolve_in='')], [item(blocks_release='no')], [item(blocks_release=1)],
               [item(paths=[])], [item(paths='src/a.py')], [item(paths=['src/a.py', 'src/a.py'])], [item(paths=[''])],
               [item(paths=[None])], [item(), item()]]
        shape = ['deferred_items is not a list of {id, title, resolve_in, blocks_release, paths}']
        twice = ['a deferred item id is given more than once']
        for value in bad:
            given = inputs()
            given['deferred_items'] = value
            wo, found = context_compiler.build_work_order(given)
            self.assertIsNone(wo, repr(value))
            self.assertEqual(found, twice if value == [item(), item()] else shape, repr(value))

    def test_a_path_that_meets_no_pattern_gives_a_finding(self):
        """TASK-267 AC2: a path of an item that meets no pattern of the contract's write_set.paths gives a finding that
        names the item."""
        wo, found = context_compiler.build_work_order(inputs([item(paths=['src/a.py', 'src/b.py'])]))
        self.assertIsNone(wo)
        self.assertEqual(found, ['deferred_items DEF-1: the path src/b.py meets no write_set.paths pattern'])


def run(payloads=(), contract=CONTRACT):
    """work_order_inputs over a repository holding the contract and a log holding its approval, its resume record and
    the given records, with no task id (the record checker refuses a task id on a deferred item's record)."""
    digest = hashlib.sha256(contract.encode('utf-8')).hexdigest()
    record_ = {'record_id': 'rec-1', 'fact_kind': 'interpretation', 'source_class': 'deterministic_tool_local',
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
    log += add('decision.execution', record_, 'exec-1', TASK)
    for k, payload in enumerate(payloads):
        log += add('record.added', payload, 'item-%d' % k, None)
    git = Git(dict(FILES, **{'docs/tasks/TASK-100.yaml': contract}))
    return base_inputs.work_order_inputs(ROOT, git.head, TASK, 's1', log, git)


class TASK267Inputs(unittest.TestCase):
    def test_the_key_is_given_empty_when_no_item_is_touched(self):
        """TASK-267 AC3: with no deferred item in the log, or none that touches the write set, the key deferred_items
        is []."""
        for payloads in ((), (opening('DEF-1', ['docs/x.md']),), (limit('DEF-1'),)):
            value, found = run(payloads)
            self.assertIsNone(found, found)
            self.assertEqual(value['deferred_items'], [])

    def test_a_touched_item_is_given(self):
        """TASK-267 AC3: an open item one of whose paths meets the write set is given with its five keys, in the log's
        order, whether it blocks the release or not (a deferred item's record has no task id: the record checker
        refuses one, so the events are read whole, as defer list reads them)."""
        value, found = run((opening('DEF-3', [MOD, 'docs/x.md'], blocking=True), opening('DEF-1', [MOD]),
                            opening('DEF-2', ['docs/y.md'])))
        self.assertIsNone(found, found)
        self.assertEqual(value['deferred_items'], [
            {'id': 'DEF-3', 'title': 't', 'resolve_in': 'M8', 'blocks_release': True, 'paths': [MOD]},
            {'id': 'DEF-1', 'title': 't', 'resolve_in': 'M8', 'blocks_release': False, 'paths': [MOD]}])

    def test_a_refusal_of_the_reader_is_a_finding(self):
        """TASK-267 AC3: a ValueError of deferred_touch.touched gives the finding "deferred_items: <text>" and no
        inputs, never an omitted field."""
        with mock.patch.object(deferred_touch, 'touched', side_effect=ValueError('refused')):
            value, found = run((opening('DEF-1'),))
        self.assertIsNone(value)
        self.assertEqual(found, ['deferred_items: refused'])

    def test_the_inputs_build_a_work_order_with_the_field(self):
        """TASK-267 AC3: the inputs of work_order_inputs, given to build_work_order, give a Work Order that carries the
        touched item and, for a log with no touched item, the Work Order of the same inputs without the key."""
        value, found = run((opening('DEF-1', [MOD]),))
        self.assertIsNone(found, found)
        wo, found = context_compiler.build_work_order(value)
        self.assertIsNone(found, found)
        self.assertEqual([x['id'] for x in wo['deferred_items']], ['DEF-1'])
        value, found = run(())
        self.assertIsNone(found, found)
        without = {k: v for k, v in value.items() if k != 'deferred_items'}
        self.assertEqual(context_compiler.build_work_order(value), context_compiler.build_work_order(without))


WRITE_SET = 'write_set:\n  paths:\n    - src/aieos_bootstrap/mod.py\n'
SRC = pathlib.Path(ROOT) / 'src' / 'aieos_bootstrap' / 'deferred_touch.py'


class TASK282Touched(unittest.TestCase):
    def test_a_name_that_ends_with_a_slash_meets_no_file_below_it(self):
        """TASK-282 AC3 (DEF-0201): an item path or a pattern that ends with "/" meets no file below it, so
        the touch misses such an item (resume_check.meet compares names from the root; DEF-0035 R2 c), and
        an item path with no "/" is met at any depth."""
        self.assertEqual(deferred_touch.touched(events(opening('DEF-1', ['src/aieos_bootstrap/'])), [MOD]), [])
        self.assertEqual(deferred_touch.touched(events(opening('DEF-1', [MOD])), ['src/aieos_bootstrap/']), [])
        self.assertEqual(listed(deferred_touch.touched(events(opening('DEF-1', ['mod.py'])), [MOD])),
                         [('DEF-1', ['mod.py'])])


class TASK282Field(unittest.TestCase):
    def test_a_work_order_with_no_touched_item_keeps_its_bytes(self):
        """TASK-282 AC3 (DEF-0201): with no key deferred_items, the Work Order of fixed inputs has exactly
        the canonical bytes pinned here, which the compiler gave before the field existed (the variant run
        of TASK-282 shows it), and its work_order_hash is the SHA-256 of those bytes."""
        empty = hashlib.sha256(b'').hexdigest()
        pinned = (
            '{"base":"%s","contract":{"acceptance_criteria":[{"AC1":""}],"contract_version":"v1",'
            '"objective":"Do it.","read_set":{"paths":[]},"task":"TASK-900","traces_to":[],'
            '"write_set":{"paths":["src/a.py"]}},"contract_hash":"%s","contract_version":"v1",'
            '"decision":"CONTINUE","layers":[{"items":[],"layer":1,"name":"constitution"},'
            '{"items":[],"layer":2,"name":"components"},'
            '{"items":[{"content":"","hash":"%s","ref":"AC1"}],"layer":3,"name":"traced"},'
            '{"items":[{"content":"","hash":"%s","ref":"src/a.py"}],"layer":4,"name":"files"},'
            '{"items":[],"layer":5,"name":"handoff"}],"session_id":"s-1","task":"TASK-900"}'
            % ('a' * 40, 'b' * 64, empty, empty))
        given = inputs()
        given['contract']['acceptance_criteria'] = [{'AC1': ''}]
        given['files'] = {'src/a.py': ''}
        wo, found = context_compiler.build_work_order(given)
        self.assertIsNone(found, found)
        body = {k: v for k, v in wo.items() if k != 'work_order_hash'}
        text = json.dumps(body, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False)
        self.assertEqual(text, pinned)
        self.assertEqual(wo['work_order_hash'], hashlib.sha256(pinned.encode('utf-8')).hexdigest())

    def test_the_tie_with_a_wildcard_a_name_with_no_slash_and_a_trailing_slash(self):
        """TASK-282 AC3 (DEF-0201): an item path with a wildcard, the path **, or a name with no "/" (met
        at any depth) is tied to the write set src/a.py by resume_check's rule, so the Work Order carries
        the item whole; a path that ends with "/" meets no file below it and gives the tie finding."""
        for paths in (['src/*.py'], ['**'], ['a.py']):
            wo, found = context_compiler.build_work_order(inputs([item(paths=paths)]))
            self.assertIsNone(found, found)
            self.assertEqual(wo['deferred_items'], [item(paths=paths)])
        wo, found = context_compiler.build_work_order(inputs([item(paths=['src/'])]))
        self.assertIsNone(wo)
        self.assertEqual(found, ['deferred_items DEF-1: the path src/ meets no write_set.paths pattern'])


class TASK282Inputs(unittest.TestCase):
    def test_a_write_set_that_is_not_a_map_of_paths_is_a_finding(self):
        """TASK-282 AC5 (DEF-0201): a write_set that is a list, or a map with no key paths, gives the finding
        "deferred_items: the patterns are not a list of strs" and no inputs, and a contract with no write_set
        gives "contract: no key write_set": no Work Order is made in any of these cases, so the reading "an
        absent write_set is read as no pattern" of TASK-267 AC3 is never reached; the code is kept."""
        self.assertEqual(CONTRACT.count(WRITE_SET), 1)
        forms = ('write_set:\n  - src/aieos_bootstrap/mod.py\n',
                 'write_set:\n  other:\n    - src/aieos_bootstrap/mod.py\n')
        for form in forms:
            value, found = run((opening('DEF-1'),), CONTRACT.replace(WRITE_SET, form))
            self.assertIsNone(value, form)
            self.assertEqual(found, ['deferred_items: the patterns are not a list of strs'], form)
        value, found = run((opening('DEF-1'),), CONTRACT.replace(WRITE_SET, ''))
        self.assertIsNone(value)
        self.assertEqual(found, ['contract: no key write_set'])

    def test_a_title_with_a_lone_surrogate_gives_no_work_order(self):
        """TASK-282 AC6 (DEF-0201): a title holding a lone surrogate, which the log keeps as a JSON escape,
        is read back by records.check_log and given in the key deferred_items, and build_work_order then
        refuses the Work Order, since UTF-8 cannot encode it (fail closed)."""
        value, found = run((opening('DEF-1', [MOD], title='\ud800'),))
        self.assertIsNone(found, found)
        self.assertEqual(value['deferred_items'][0]['title'], '\ud800')
        wo, found = context_compiler.build_work_order(value)
        self.assertIsNone(wo)
        self.assertEqual(found, ['inputs.deferred_items[0].title is a str UTF-8 cannot encode'])


class TASK282Purity(unittest.TestCase):
    def test_imports_and_names(self):
        """TASK-282 AC4 (DEF-0201; TASK-267 AC1): deferred_touch.py imports only deferred_items and
        resume_check of the package and uses only read_items and matches of them; it names no builtin
        that opens, runs or imports; its only method calls are read_items, matches, and items, get and
        append on a dict or a list; so it reads no file and appends nothing to a log."""
        tree = ast.parse(SRC.read_bytes().decode('utf-8'))
        names = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                names |= {a.name for a in n.names}
            elif isinstance(n, ast.ImportFrom):
                names |= {'%s.%s' % (n.module, a.name) for a in n.names}
        self.assertEqual(names, {'aieos_bootstrap.deferred_items', 'aieos_bootstrap.resume_check'})
        used = {}
        for n in ast.walk(tree):
            if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in (
                    'deferred_items', 'resume_check'):
                used.setdefault(n.value.id, set()).add(n.attr)
        self.assertEqual(used, {'deferred_items': {'read_items'}, 'resume_check': {'matches'}})
        refused = {'open', 'exec', 'eval', 'compile', '__import__', '__builtins__', 'subprocess', 'os'}
        self.assertFalse({n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} & refused)
        calls = {n.func.attr for n in ast.walk(tree)
                 if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}
        self.assertEqual(calls, {'read_items', 'items', 'get', 'matches', 'append'})


if __name__ == '__main__':
    unittest.main()
