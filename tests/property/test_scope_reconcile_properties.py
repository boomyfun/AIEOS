"""Property tests of aieos_bootstrap.scope_reconcile (task TASK-034 AC15): for random well-formed stand-in repositories
and logs (standard library only, fixed seeds), the result equals what scope_drift.claims gives on the facts read, the
policy and the workflow are read only at the first parent, and a second run appends nothing new. No file is opened.
Each test names its criteria in its own docstring."""

import datetime
import hashlib
import random
import re
import unittest

from aieos_bootstrap import eventlog, gitread, scope_drift, scope_reconcile

NOW = datetime.datetime(2026, 10, 15, 9, 0, 0, tzinfo=datetime.timezone.utc)
REC = 'aieos-core (property)'
POLICY_TEXT = '\n'.join([
    '## 3. The rules', '', '```yaml', 'policy_version: v3',
    'non_task_paths: ["docs/History/**", "docs/Lessons/**"]', 'risk_rules:',
    '  - match: { paths: ["docs/**", "*.md"] }', '    risk: low',
    '  - match: { paths: ["src/**", "tests/**"] }', '    risk: medium',
    '  - match: { component_tags: [governor] }', '    risk: high',
    '  - match: { paths: [".github/**"] }', '    risk: critical', '```', ''])
WORKFLOW_TEXT = "x:\n  EVALUATOR = ['.github/**', 'src/aieos_bootstrap/**', 'tests/unit/**']\n"
PATHS = ['docs/History/a.md', 'docs/Lessons/b.md', 'docs/spec.md', 'src/aieos_bootstrap/m.py', 'src/other.py',
         'tests/unit/t.py', '.github/w.yml', 'README.md', 'docs/specs/risk-rules-gov-aieos.md']
TASKS = ['TASK-090', 'TASK-091']
# The oracle's own reading of POLICY_TEXT and WORKFLOW_TEXT, written by hand (TASK-228, DEF-0061 t1): the expected
# claims are computed from these, not from the module under test.
RULES = [{'match': ['docs/**', '*.md'], 'class': 'low'}, {'match': ['src/**', 'tests/**'], 'class': 'medium'},
         {'match': ['src/**', 'tests/**'], 'class': 'high'}, {'match': ['.github/**'], 'class': 'critical'}]
EVALUATOR = ['.github/**', 'src/aieos_bootstrap/**', 'tests/unit/**']
NON_TASK = ['docs/History/**', 'docs/Lessons/**']


def oid(*parts):
    return hashlib.sha256('\n'.join(parts).encode('utf-8')).hexdigest()


class Repo:
    def __init__(self):
        self.objects, self.paths, self.reads, self.first, self.trees = {}, {}, [], {}, {}

    def tree(self, files):
        entries, sub = {}, {}
        for path, text in files.items():
            head, _, rest = path.partition('/')
            if rest:
                sub.setdefault(head, {})[rest] = text
            else:
                bid = oid('blob', path, text)
                self.objects[bid] = text.encode('utf-8')
                entries[head] = ('blob', bid)
        for name, inner in sub.items():
            entries[name] = ('tree', self.tree(inner))
        # the raw tree of git: the mode without leading zeros, a space, the name, a NUL and the id in binary (TASK-229)
        raw = b''.join(('40000' if k == 'tree' else '100644').encode('ascii') + b' ' + n.encode('utf-8') + b'\0'
                       + bytes.fromhex(i) for n, (k, i) in sorted(entries.items()))
        tid = oid('tree', repr(raw))
        self.trees[tid] = raw
        return tid

    def commit(self, name, parents, files, paths, trailers):
        cid = oid('commit', name)
        tail = '\n' + '\n'.join('AIEOS-Task: %s' % t for t in trailers) + '\n' if trailers else ''
        msg = 'Change %s\n' % name + tail
        head = 'tree %s\n' % self.tree(files) + ''.join('parent %s\n' % p for p in parents)
        self.objects[cid] = (head + 'author A <a> 1 +0000\ncommitter A <a> 1 +0000\n\n' + msg).encode('utf-8')
        self.paths[cid] = paths
        if len(parents) > 1:
            self.first[cid] = parents[0]
        return cid, head.split('\n')[0].split()[1]

    def __call__(self, repo, args, *rest):
        self.reads.append(list(args))
        if args[:2] == ['cat-file', '-p'] and args[2] in self.objects:
            return {'exit': 0, 'out': self.objects[args[2]], 'err': b'', 'error': None}
        if args[:2] == ['cat-file', 'tree'] and args[2] in self.trees:
            return {'exit': 0, 'out': self.trees[args[2]], 'err': b'', 'error': None}
        if args[:2] == ['cat-file', '-t'] and (args[2] in self.objects or args[2] in self.trees):
            return {'exit': 0, 'out': (b'tree\n' if args[2] in self.trees else b'blob\n'), 'err': b'', 'error': None}
        one = args[:-1] == gitread.DIFF_TREE and args[-1] not in self.first
        two = args[:-2] == gitread.DIFF_PARENT and args[-1] in self.first and args[-2] == self.first[args[-1]]
        if (one or two) and args[-1] in self.paths:
            return {'exit': 0, 'out': b''.join(p.encode('utf-8') + b'\0' for p in self.paths[args[-1]]), 'err': b'',
                    'error': None}
        return {'exit': 128, 'out': b'', 'err': b'fatal', 'error': None}


class Memory:
    def __init__(self):
        self.log = b''

    def read_log(self, root):
        return self.log

    def append(self, root, event_type, payload, event_id, appended_at, recorder, task_id=None, fencing_token=None):
        r = eventlog.append(self.log, event_type, payload, event_id, appended_at, task_id=task_id)
        if r.result == 'appended':
            self.log += r.line
        return r


def random_world(rng, k):
    repo, mem = Repo(), Memory()
    base = {scope_reconcile.POLICY_PATH: POLICY_TEXT, scope_reconcile.WORKFLOW_PATH: WORKFLOW_TEXT}
    p, _ = repo.commit('p%d' % k, [], base, ['README.md'], [])
    loose = POLICY_TEXT.replace('"docs/Lessons/**"]', '"docs/Lessons/**", "src/**"]')
    child = dict(base, **{scope_reconcile.POLICY_PATH: loose})
    paths = rng.sample(PATHS, rng.randint(1, 4))
    trailers = rng.sample(TASKS, rng.randint(0, 1))
    contracts, states = {}, {}
    for t in trailers:
        data = ('contract %s %d' % (t, k)).encode('utf-8')
        # The log approves these bytes, other bytes (a differing hash, TASK-228) or nothing.
        approval = rng.choice(['same', 'same', 'same', 'other', 'none'])
        if approval != 'none':
            approved = data if approval == 'same' else data + b' revised'
            r = eventlog.append(mem.log, 'task.approved', {'contract_version': 'v1',
                                                           'contract_hash': hashlib.sha256(approved).hexdigest(),
                                                           'approval_record': 'ap'}, 'e-%s' % t, NOW, task_id=t)
            mem.log += r.line
        given = rng.random() < 0.8
        if given:
            contracts[t] = {'contract_bytes': data, 'write_set': rng.sample(PATHS, rng.randint(1, 5))}
        if approval == 'none':
            states[t] = 'no task.approved event'
        elif not given:
            states[t] = 'no value given'
        else:
            states[t] = hashlib.sha256(data).hexdigest() if approval == 'same' else 'hash differs'
    parents = [p]
    if rng.random() < 0.3:
        q, _ = repo.commit('q%d' % k, [p], child, ['README.md'], [])
        parents.append(q)
    c, ctree = repo.commit('c%d' % k, parents, child, paths, trailers)
    return repo, mem, p, c, ctree, paths, trailers, contracts, states, len(parents)


class Properties(unittest.TestCase):
    def test_the_result_equals_claims_on_the_facts_read(self):
        """TASK-034 AC15, TASK-034 AC6, TASK-034 AC7 and TASK-228 AC5 (DEF-0061 t1): the event is appended exactly when
        claims, given the facts the oracle states for the first parent and the contracts whose hash the log approves,
        returns one; detected, exempt and the contract facts agree; every kind of case occurs."""
        self.assertEqual(scope_reconcile.rules_from_policy(POLICY_TEXT), RULES + [
            {'match': list(scope_reconcile.FLOOR_PATHS), 'class': 'critical'}])
        self.assertEqual(scope_reconcile.evaluator_from_workflow(WORKFLOW_TEXT), EVALUATOR)
        rng = random.Random(3401)
        seen = dict.fromkeys(['matched', 'hash differs', 'no value given', 'no task.approved event', 'no trailer',
                              'merge', 'one parent', 'claim', 'exempt', 'not detected'], 0)
        for k in range(300):
            repo, mem, p, c, ctree, paths, trailers, contracts, states, count = random_world(rng, k)
            approved = {t: contracts[t]['write_set'] for t in trailers if len(states[t]) == 64}
            want = scope_drift.claims({'commit': c, 'parents': 1, 'trailer_tasks': trailers, 'changed_paths': paths,
                                       'contracts': approved, 'non_task': NON_TASK, 'risk_rules': RULES,
                                       'evaluator': EVALUATOR,
                                       'constitution_path': 'docs/pre-genesis/constitution.md',
                                       'policy_path': 'docs/specs/risk-rules-gov-aieos.md'})
            out = scope_reconcile.reconcile_scope('/s', '/r', c, {'contracts': contracts}, REC, NOW, read=repo,
                                                  read_log=mem.read_log, append=mem.append)
            self.assertEqual(out['result'], 'reconciled', out)
            self.assertEqual((out['detected'], out['exempt']), (want['detected'], want['exempt']), k)
            self.assertEqual(out['appended'], [e['event_id'] for e in want['events']], k)
            self.assertEqual(out['facts']['contracts'], states, k)
            self.assertEqual(out['facts']['parent'], p, k)
            for state in states.values():
                seen['matched' if len(state) == 64 else state] += 1
            seen['no trailer'] += not trailers
            seen['merge' if count > 1 else 'one parent'] += 1
            seen['claim'] += bool(want['events'])
            seen['exempt'] += want['exempt']
            seen['not detected'] += not want['detected']
        self.assertTrue(all(seen.values()), seen)

    def test_the_files_are_read_only_at_the_first_parent(self):
        """TASK-034 AC15 and TASK-034 AC3: the commit's own tree (which holds a looser policy) is never read."""
        rng = random.Random(3402)
        for k in range(100):
            repo, mem, p, c, ctree, paths, trailers, contracts = random_world(rng, k)[:8]
            out = scope_reconcile.reconcile_scope('/s', '/r', c, {'contracts': contracts}, REC, NOW, read=repo,
                                                  read_log=mem.read_log, append=mem.append)
            self.assertEqual(out['result'], 'reconciled', out)
            self.assertNotIn(['cat-file', '-p', ctree], repo.reads)

    def test_a_second_run_appends_nothing_new(self):
        """TASK-034 AC15 and TASK-034 AC7: a rerun with the same facts appends nothing and reports the event as a
        duplicate."""
        rng = random.Random(3403)
        total = 0
        for k in range(100):
            repo, mem, p, c, ctree, paths, trailers, contracts = random_world(rng, k)[:8]
            first = scope_reconcile.reconcile_scope('/s', '/r', c, {'contracts': contracts}, REC, NOW, read=repo,
                                                    read_log=mem.read_log, append=mem.append)
            log = mem.log
            second = scope_reconcile.reconcile_scope('/s', '/r', c, {'contracts': contracts}, REC, NOW, read=repo,
                                                     read_log=mem.read_log, append=mem.append)
            self.assertEqual(mem.log, log)
            self.assertEqual((second['appended'], second['duplicate']), ([], first['appended']))
            total += len(first['appended'])
        self.assertGreater(total, 0)


class Naming(unittest.TestCase):
    def test_every_test_names_its_criteria(self):
        """TASK-035 AC7 (as amended by TASK-228 AC5): every test function of this module names "TASK-034 ACn",
        "TASK-035 ACn" or "TASK-228 ACn" (at least one) in its own docstring, and no other task's AC in qualified form;
        the loaded classes' docstrings are read, not this file."""
        tests = [(cls.__name__, name, getattr(cls, name).__doc__ or '') for cls in list(globals().values())
                 if isinstance(cls, type) and issubclass(cls, unittest.TestCase) for name in vars(cls)
                 if name.startswith('test_')]
        self.assertGreater(len(tests), 3)
        for cls_name, name, doc in tests:
            named = set(re.findall(r'(TASK-\d+) AC', doc))
            self.assertTrue(named, (cls_name, name))
            self.assertLessEqual(named, {'TASK-034', 'TASK-035', 'TASK-228', 'TASK-229'}, (cls_name, name))


if __name__ == '__main__':
    unittest.main()
