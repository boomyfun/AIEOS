"""Unit tests of aieos_bootstrap.scope_reconcile (task TASK-034, its rules R1 to R10); every rule has at least one
passing case and one failing case. The repository is a stand-in answering in gitread.run's result form and the log is
kept in memory and appended by eventlog.append. The tests write and remove no file, and open none except the module's
own source, read for R9's script checks (TASK-034 AC14). Each test names the criteria it stands for in its own
docstring."""

import ast
import datetime
import hashlib
import pathlib
import re
import unittest

from aieos_bootstrap import eventlog, gitread, records, resume_check, scope_drift, scope_reconcile, writer

SRC = pathlib.Path(__file__).resolve().parents[2] / 'src' / 'aieos_bootstrap' / 'scope_reconcile.py'
NOW = datetime.datetime(2026, 10, 15, 9, 0, 0, tzinfo=datetime.timezone.utc)
REC = 'aieos-core (unit)'
POLICY_TEXT = '\n'.join([
    '# The risk rules', '', '## 3. The rules', '', '```yaml', 'policy_version: v3',
    'non_task_paths: ["docs/History/**", "docs/Progress/**", "docs/Deferred/**", "docs/Lessons/**"]', 'risk_rules:',
    '  # R1, low.', '  - match: { paths: ["docs/**", "*.md"] }', '    risk: low',
    '  - match: { paths: ["src/**", "tests/**"] }', '    risk: medium',
    '  # R3, high, by tags.', '  - match: { component_tags: [auth, governor, verification] }', '    risk: high',
    '  - match: { paths: ["docs/plan/**", "docs/WORKING-RECORDS.md"] }', '    risk: high',
    '  - match: { paths: ["**/contracts/**"] }', '    risk: critical',
    '  - match: { paths: ["docs/pre-genesis/**", "docs/specs/**"] }', '    risk: critical',
    '  - match: { paths: [".github/**"] }', '    risk: critical',
    '```', '', '## 4. After', ''])
EVAL_LINES = ["          EVALUATOR = ['.github/**', 'src/aieos_bootstrap/**', 'tests/conformance/**',",
              "                       'docs/records/**', 'tests/unit/**', 'tests/integration/**', 'tests/property/**']"]
WORKFLOW_TEXT = '\n'.join(['jobs:', '  run: |'] + EVAL_LINES + ['          pass', '  again: |'] + EVAL_LINES + [''])
EVALUATOR = ['.github/**', 'src/aieos_bootstrap/**', 'tests/conformance/**', 'docs/records/**', 'tests/unit/**',
             'tests/integration/**', 'tests/property/**']
CONTRACT = b'task: TASK-090\nwrite_set: [src/x.py]\n'


def oid(*parts):
    return hashlib.sha256('\n'.join(parts).encode('utf-8')).hexdigest()


class Repo:
    """A stand-in repository: objects {id: bytes} for "cat-file -p" of a commit or a blob, trees {id: entries} for the
    raw form "cat-file tree <id>" (TASK-229: each entry is [mode, name as bytes, hexadecimal id]; the answer is the raw
    tree of git: the mode without leading zeros, a space, the name, a NUL and the id in binary) and changed paths
    {commit: [paths]} for diff-tree (for a merge, the paths against its first parent, answered only to the two-id form
    naming that parent). "cat-file -p" of a tree id fails here, so a module that still read a tree as text would be
    refused. reads lists every args list asked."""

    def __init__(self):
        self.objects, self.paths, self.reads, self.first, self.trees = {}, {}, [], {}, {}
        self.extra = {}  # {tree id: bytes appended to its raw form}, for a tree out of form
        self.kinds = {}  # {object id: the type "cat-file -t" answers}, for an id that is not a tree or a blob

    def tree(self, files):
        """Store the trees for {path: text} and return the root tree's id."""
        entries = {}
        sub = {}
        for path, text in files.items():
            head, _, rest = path.partition('/')
            if rest:
                sub.setdefault(head, {})[rest] = text
            else:
                b = text.encode('utf-8') if isinstance(text, str) else text
                bid = oid('blob', path, repr(b))
                self.objects[bid] = b
                entries[head] = ('blob', bid)
        for name, files_in in sub.items():
            entries[name] = ('tree', self.tree(files_in))
        listing = [['040000' if k == 'tree' else '100644', n.encode('utf-8'), i]
                   for n, (k, i) in sorted(entries.items())]
        tid = oid('tree', repr(listing))
        self.trees[tid] = listing
        return tid

    def raw(self, tid):
        """The raw bytes of the stand-in tree tid, as git prints them for "cat-file tree"."""
        return b''.join(mode.lstrip('0').encode('ascii') + b' ' + name + b'\0' + bytes.fromhex(i)
                        for mode, name, i in self.trees[tid]) + self.extra.get(tid, b'')

    def commit(self, name, parents, files, paths, trailer=None):
        cid = oid('commit', name)
        msg = 'Change %s\n' % name + ('\n%s\n' % trailer if trailer else '')
        head = 'tree %s\n' % self.tree(files) + ''.join('parent %s\n' % p for p in parents)
        self.objects[cid] = (head + 'author A <a> 1 +0000\ncommitter A <a> 1 +0000\n\n' + msg).encode('utf-8')
        self.kinds[cid] = 'commit'
        self.paths[cid] = paths
        if len(parents) > 1:
            self.first[cid] = parents[0]
        return cid

    def __call__(self, repo, args, *rest):
        self.reads.append(list(args))
        if args[:2] == ['cat-file', '-p'] and args[2] in self.objects:
            return {'exit': 0, 'out': self.objects[args[2]], 'err': b'', 'error': None}
        if args[:2] == ['cat-file', 'tree'] and args[2] in self.trees:
            return {'exit': 0, 'out': self.raw(args[2]), 'err': b'', 'error': None}
        if args[:2] == ['cat-file', '-t'] and (args[2] in self.objects or args[2] in self.trees):
            kind = self.kinds.get(args[2], 'tree' if args[2] in self.trees else 'blob')
            return {'exit': 0, 'out': kind.encode('ascii') + b'\n', 'err': b'', 'error': None}
        one = args[:-1] == gitread.DIFF_TREE and args[-1] not in self.first
        two = args[:-2] == gitread.DIFF_PARENT and args[-1] in self.first and args[-2] == self.first[args[-1]]
        if (one or two) and args[-1] in self.paths:
            return {'exit': 0, 'out': b''.join(p.encode('utf-8') + b'\0' for p in self.paths[args[-1]]), 'err': b'',
                    'error': None}
        return {'exit': 128, 'out': b'', 'err': b'fatal', 'error': None}


class Memory:
    """An event log kept in memory, read by read_log and appended by eventlog.append."""

    def __init__(self):
        self.log = b''
        self.calls = []

    def read_log(self, root):
        return self.log

    def add(self, event_type, payload, event_id, task_id=None):
        r = eventlog.append(self.log, event_type, payload, event_id, NOW, task_id=task_id)
        if r.result != 'appended':
            raise AssertionError(r.findings)
        self.log += r.line

    def append(self, root, event_type, payload, event_id, appended_at, recorder, task_id=None, fencing_token=None):
        self.calls.append((event_type, payload, event_id, task_id, fencing_token))
        r = eventlog.append(self.log, event_type, payload, event_id, appended_at, task_id=task_id)
        if r.result == 'appended':
            self.log += r.line
        return r


def approve(mem, task, data, n=1):
    mem.add('task.approved', {'contract_version': 'v%d' % n, 'contract_hash': hashlib.sha256(data).hexdigest(),
                              'approval_record': 'ap-%s-%d' % (task, n)}, 'e-ap-%s-%d' % (task, n), task)


BASE_FILES = {scope_reconcile.POLICY_PATH: POLICY_TEXT, scope_reconcile.WORKFLOW_PATH: WORKFLOW_TEXT,
              'README.md': 'r\n'}


def world(paths, trailer=None, parent_files=None, child_files=None):
    """A repository with a parent commit P (holding the base files) and a child commit C changing paths."""
    repo = Repo()
    p = repo.commit('P', [], BASE_FILES if parent_files is None else parent_files, ['README.md'])
    c = repo.commit('C', [p], child_files if child_files is not None else {'README.md': 'other\n'}, paths, trailer)
    return repo, p, c


def run(repo, c, mem=None, contracts=None, **kw):
    mem = Memory() if mem is None else mem
    out = scope_reconcile.reconcile_scope('/state', '/repo', c, {'contracts': contracts or {}}, REC, NOW, read=repo,
                                          read_log=mem.read_log, append=mem.append, **kw)
    return out, mem


class Arguments(unittest.TestCase):
    def test_each_malformed_argument_is_refused_and_nothing_is_read(self):
        """TASK-034 AC1 and TASK-034 AC9: each wrong argument gives a refusal "argument" naming it; no read, no
        append."""
        repo, p, c = world(['src/x.py'])
        good = dict(root='/state', repo='/repo', commit=c, values={'contracts': {}}, recorder=REC, now=NOW)
        bad = [('root', ''), ('repo', None), ('commit', 'C' * 40), ('commit', 'a' * 39), ('values', {}),
               ('values', {'contracts': []}), ('values', {'contracts': {'X-1': {}}}),
               ('values', {'contracts': {'TASK-1': {'contract_bytes': 'x', 'write_set': []}}}),
               ('values', {'contracts': {'TASK-1': {'contract_bytes': b'x', 'write_set': [1]}}}),
               ('recorder', ''), ('now', datetime.datetime(2026, 1, 1)),
               ('now', datetime.datetime(2026, 1, 1, tzinfo=datetime.timezone(datetime.timedelta(hours=7))))]
        for key, value in bad:
            mem = Memory()
            args = dict(good, **{key: value})
            out = scope_reconcile.reconcile_scope(args['root'], args['repo'], args['commit'], args['values'],
                                                  args['recorder'], args['now'], read=repo, read_log=mem.read_log,
                                                  append=mem.append)
            self.assertEqual((out['result'], out['reason']), ('refused', 'argument'), key)
            self.assertTrue(any(key in f for f in out['findings']), (key, out['findings']))
            self.assertEqual(mem.calls, [])
        self.assertEqual(repo.reads, [])

    def test_good_arguments_are_accepted(self):
        """TASK-034 AC1: well-formed arguments pass the check and the run reads the commit."""
        repo, p, c = world(['README.md'])
        out, mem = run(repo, c)
        self.assertEqual(out['result'], 'reconciled', out)
        self.assertEqual(repo.reads[0], ['cat-file', '-p', c])


class TheCommit(unittest.TestCase):
    def test_a_root_is_uncovered_with_no_further_read(self):
        """TASK-034 AC2 and TASK-034 AC6 (as amended by TASK-228 AC1): a root commit: "not one parent", one read only,
        claims not called (nothing appended), facts None."""
        repo = Repo()
        p = repo.commit('P', [], BASE_FILES, ['README.md'])
        out, mem = run(repo, p)
        self.assertEqual(out['result'], 'reconciled')
        self.assertEqual(out['uncovered'], [{'ref': p, 'detail': 'not one parent'}])
        self.assertEqual(repo.reads, [['cat-file', '-p', p]])
        self.assertEqual((out['facts'], out['appended'], mem.calls), (None, [], []))

    def test_no_changed_path_is_uncovered_and_claims_is_not_called(self):
        """TASK-034 AC2: a one-parent commit with no changed path: "no changed path", no base read, no event."""
        repo, p, c = world([])
        out, mem = run(repo, c)
        self.assertEqual(out['uncovered'], [{'ref': c, 'detail': 'no changed path'}])
        self.assertEqual(len(repo.reads), 2)
        self.assertEqual((out['facts'], mem.calls, out['detected']), (None, [], False))

    def test_failed_reads_and_parse_errors_are_refused_git(self):
        """TASK-034 AC2: a failed commit read, a commit out of form, a failed diff-tree and paths out of form are each
        refused "git" with no event."""
        repo, p, c = world(['src/x.py'])
        out, _ = run(repo, 'f' * 40)
        self.assertEqual((out['result'], out['reason']), ('refused', 'git'))
        repo2, p2, c2 = world(['src/x.py'])
        repo2.objects[c2] = b'not a commit'
        self.assertEqual(run(repo2, c2)[0]['reason'], 'git')
        repo3, p3, c3 = world(['src/x.py'])
        del repo3.paths[c3]
        self.assertEqual(run(repo3, c3)[0]['reason'], 'git')
        repo4, p4, c4 = world(['src/x.py'])
        orig = repo4.__call__

        def bad_paths(repo_, args, *rest):
            r = orig(repo_, args)
            if args[0] == 'diff-tree':
                r = dict(r, out=b'\xff\xfe')
            return r
        self.assertEqual(run(bad_paths, c4)[0]['reason'], 'git')
        no_form = run(lambda r, a, *x: None, c)[0]
        self.assertEqual(no_form['reason'], 'git')

    def test_a_trailer_out_of_form_passes_no_trailer_task(self):
        """TASK-034 AC2 (the trailer reading): "AIEOS-Task: nonsense" makes the commit detected, a claim, with
        "trailer out of form"; a well-formed trailer is passed on."""
        repo, p, c = world(['src/x.py'], trailer='AIEOS-Task: nonsense')
        out, mem = run(repo, c)
        self.assertIn({'ref': c, 'detail': 'trailer out of form'}, out['uncovered'])
        self.assertTrue(out['detected'])
        self.assertEqual(len(out['appended']), 1)
        self.assertEqual(mem.calls[0][1]['entities'], [])
        repo2, p2, c2 = world(['src/x.py'], trailer='AIEOS-Task: TASK-090')
        out2, mem2 = run(repo2, c2)
        self.assertNotIn({'ref': c2, 'detail': 'trailer out of form'}, out2['uncovered'])
        self.assertEqual(mem2.calls[0][1]['entities'], ['TASK-090'])

    def test_an_empty_task_trailer_value_passes_no_trailer_task(self):
        """TASK-176 AC5: a last paragraph "AIEOS-Task: " (an empty value) gives "trailer out of form" and passes no
        trailer task."""
        repo, p, c = world(['src/x.py'], trailer='AIEOS-Task: ')
        out, mem = run(repo, c)
        self.assertIn({'ref': c, 'detail': 'trailer out of form'}, out['uncovered'])
        self.assertTrue(out['detected'])
        self.assertEqual(mem.calls[0][1]['entities'], [])


class BaseRead(unittest.TestCase):
    def test_the_files_are_read_at_the_first_parent_never_at_the_commit(self):
        """TASK-034 AC3 and TASK-034 AC8: the commit's own tree holds a policy that would exempt everything; the run
        reads the parent's, so a change under src/ is still a claim, and the facts name the parent's blobs."""
        loose = POLICY_TEXT.replace('"docs/Lessons/**"]', '"docs/Lessons/**", "src/**"]')
        child = dict(BASE_FILES, **{scope_reconcile.POLICY_PATH: loose})
        repo, p, c = world(['src/x.py'], child_files=child)
        out, mem = run(repo, c)
        self.assertEqual(len(out['appended']), 1)
        self.assertEqual(out['facts']['parent'], p)
        self.assertEqual(out['facts']['policy_blob'], oid('blob', 'risk-rules-gov-aieos.md',
                                                          repr(POLICY_TEXT.encode('utf-8'))))
        child_tree = repo.objects[c].decode('utf-8').split('\n')[0].split()[1]
        self.assertNotIn(['cat-file', 'tree', child_tree], repo.reads)
        self.assertNotIn(['cat-file', '-p', child_tree], repo.reads)

    def test_each_fail_closed_case_of_the_walk_is_refused_base(self):
        """TASK-034 AC3: a listing line out of form, a missing element, a blob where a tree is expected, a tree where a
        blob is expected, a failed read and bytes that do not decode are each refused "base" with no event."""
        cases = []
        repo, p, c = world(['src/x.py'])
        ptree = repo.objects[p].decode('utf-8').split('\n')[0].split()[1]
        repo.extra[ptree] = b'garbage line\n'
        cases.append(repo)
        files = dict(BASE_FILES)
        del files[scope_reconcile.WORKFLOW_PATH]
        cases.append(world(['src/x.py'], parent_files=files)[0])
        cases.append(world(['src/x.py'], parent_files={'docs': 'a blob\n',
                                                       scope_reconcile.WORKFLOW_PATH: WORKFLOW_TEXT})[0])
        cases.append(world(['src/x.py'], parent_files={'docs/specs/risk-rules-gov-aieos.md/x': 't',
                                                       '.github/workflows/aieos-checks.yml': WORKFLOW_TEXT})[0])
        repo5, p5, c5 = world(['src/x.py'])
        ptree5 = repo5.objects[p5].decode('utf-8').split('\n')[0].split()[1]
        del repo5.trees[ptree5]
        cases.append(repo5)
        undecodable = dict(BASE_FILES, **{scope_reconcile.POLICY_PATH: b'\xff\xfe'})
        cases.append(world(['src/x.py'], parent_files=undecodable)[0])
        for k, r in enumerate(cases):
            commit = [cid for cid, b in r.objects.items() if b.startswith(b'tree') and b'parent ' in b][0]
            mem = Memory()
            out = scope_reconcile.reconcile_scope('/state', '/repo', commit, {'contracts': {}}, REC, NOW, read=r,
                                                  read_log=mem.read_log, append=mem.append)
            self.assertEqual((out['result'], out['reason']), ('refused', 'base'), (k, out))
            self.assertEqual(mem.calls, [])

    def test_read_base_gives_both_files(self):
        """TASK-034 AC3: read_base gives the two blob ids and texts."""
        repo, p, c = world(['src/x.py'])
        got = scope_reconcile.read_base('/repo', p, repo)
        self.assertEqual(set(got), {'policy_blob', 'policy', 'workflow_blob', 'workflow'})
        self.assertEqual((got['policy'], got['workflow']), (POLICY_TEXT, WORKFLOW_TEXT))


class PolicyFacts(unittest.TestCase):
    def test_the_rules_are_translated_into_match_and_class_only(self):
        """TASK-034 AC4: every entry becomes exactly {match, class}; component_tags give src/** and tests/**; the
        floor's own rule stands last (TASK-384)."""
        rules = scope_reconcile.rules_from_policy(POLICY_TEXT)
        self.assertEqual(len(rules), 8)
        self.assertEqual(rules[7], {'match': list(scope_reconcile.FLOOR_PATHS), 'class': 'critical'})
        self.assertTrue(all(set(r) == {'match', 'class'} for r in rules))
        self.assertEqual(rules[0], {'match': ['docs/**', '*.md'], 'class': 'low'})
        self.assertEqual(rules[2], {'match': ['src/**', 'tests/**'], 'class': 'high'})

    def test_the_floor(self):
        """TASK-034 AC4 as TASK-384 AC1 and AC2 add to it: a rule that gives low to a path that is not for texts, a tags
        rule among them, is the refused rule and is named by floor_findings; behind rules that are all in form stands
        the floor's own; a list with a refused rule and an empty list get none."""
        text = '## 3. The rules\n\n```yaml\nrisk_rules:\n  - match: { %s }\n    risk: %s\n```\n'
        for match in ('**', '*', 'app/**', 'Docs/**', 'docs*/**', 'docs', '*md', '**/docs/**', 'x.md/**',
                      'docs/**", "a.py'):
            given = text % ('paths: ["%s"]' % match, 'low')
            self.assertEqual(scope_reconcile.rules_from_policy(given), [scope_reconcile.REFUSED_RULE], match)
            found = scope_reconcile.floor_findings(given)
            self.assertEqual(len(found), 1, match)
            self.assertIn('rule 1 gives low to "%s"' % match.split('"')[-1], found[0])
            self.assertIn('medium is the least', found[0])
            for risk in ('medium', 'high', 'critical'):
                other = text % ('paths: ["%s"]' % match, risk)
                self.assertEqual(scope_reconcile.rules_from_policy(other)[0]['class'], risk, match)
                self.assertEqual(scope_reconcile.floor_findings(other), [])
        for match in ('docs/**', '*.md', 'docs/a.py', 'app/*.md', '**/*.md', 'docs/**/x'):
            given = text % ('paths: ["%s"]' % match, 'low')
            self.assertEqual(scope_reconcile.rules_from_policy(given), [
                {'match': [match], 'class': 'low'}, {'match': list(scope_reconcile.FLOOR_PATHS), 'class': 'critical'}])
        tags = text % ('component_tags: [auth]', 'low')
        self.assertEqual(scope_reconcile.rules_from_policy(tags), [scope_reconcile.REFUSED_RULE])
        self.assertEqual(scope_reconcile.rules_from_policy('## 3. The rules\n\n```yaml\nrisk_rules:\n```\n'), [])

    def test_what_the_floor_raises_and_what_it_does_not_see(self):
        """TASK-034 AC4 as TASK-384 AC2 adds to it: a fixed path is critical at the depth that specification 2 section
        10b gives it, over a rule that classes docs/** and *.md low. Its two limits, shown and not closed: a program
        below docs/ stays low, as does a file at the root named docs, and so does a text that steers an AI and is not
        on the list; a folder called contracts for another reason is critical. A third, of the start check (DEF-0254):
        a write path with "*" in an earlier name can be low there though it also stands for a program elsewhere."""
        rules = scope_reconcile.rules_from_policy('## 3. The rules\n\n```yaml\nrisk_rules:\n'
                                                  '  - match: { paths: ["docs/**", "*.md"] }\n    risk: low\n```\n')
        self.assertEqual([r['class'] for r in rules], ['low', 'critical'])
        for path in (writer.STATE_DIR + '/project.yaml', '.github/x.yml', '.claude/a.md', 'app/.claude/a.md',
                     'docs/.claude-plugin/plugin.json', 'CLAUDE.md', 'docs/CLAUDE.md', 'app/CLAUDE.local.md',
                     'docs/AGENTS.md', 'x/.mcp.json', 'docs/CODEOWNERS', '.env', 'docs/.env', 'docs/.env.local',
                     'migrations/1.sql', 'docs/x/migrations/1.md', 'docs/contracts/a.md'):
            self.assertEqual(scope_drift.path_class(rules, path), 'critical', path)
        for path in ('docs', 'docs/tool.py', 'docs/build.sh', 'GEMINI.md', 'docs/copilot-instructions.md',
                     'app/contract.md'):
            self.assertEqual(scope_drift.path_class(rules, path), 'low', path)
        for path in ('app/a.py', 'app/key.pem', 'app/' + writer.STATE_DIR + '/x', 'docs.txt'):
            self.assertIsNone(scope_drift.path_class(rules, path), path)
        given = [{'match': {'paths': r['match']}, 'risk': r['class']} for r in rules]
        for path, want in (('d*/x.py', ('low', [])), ('data/x.py', ('low', ['data/x.py'])), ('x.py', ('critical', []))):
            contract = {'risk': 'low', 'write_set': {'paths': [path]}}
            self.assertEqual(resume_check._task_risk({'contract': contract, 'risk_rules': given}), want, path)

    def test_an_entry_out_of_form_is_passed_on_as_the_refused_rule(self):
        """TASK-034 AC4: an unknown match key, an unknown class, an entry without its risk line, a block or key that
        cannot be found: the refused rule, so no path is non-task (a commit under docs/History is a claim)."""
        variants = [POLICY_TEXT.replace('{ paths: ["**/contracts/**"] }', '{ files: ["**/contracts/**"] }'),
                    POLICY_TEXT.replace('    risk: low', '    risk: lowest'),
                    POLICY_TEXT.replace('  - match: { paths: [".github/**"] }\n    risk: critical\n',
                                        '  - match: { paths: [".github/**"] }\n'),
                    POLICY_TEXT.replace('risk_rules:', 'rules:'),
                    POLICY_TEXT.replace('```yaml', '```')]
        for text in variants:
            rules = scope_reconcile.rules_from_policy(text)
            self.assertIn(scope_reconcile.REFUSED_RULE, rules, text[:0])
            out = scope_drift.claims({'commit': 'c' * 40, 'parents': 1, 'trailer_tasks': [],
                                      'changed_paths': ['docs/History/x.md'], 'contracts': {},
                                      'non_task': scope_drift.non_task_list(POLICY_TEXT), 'risk_rules': rules,
                                      'evaluator': EVALUATOR, 'constitution_path': 'a', 'policy_path': 'b'})
            self.assertEqual((out['detected'], out['exempt'], len(out['events'])), (True, False, 1))
        files = dict(BASE_FILES, **{scope_reconcile.POLICY_PATH: variants[0]})
        repo, p, c = world(['docs/History/x.md'], parent_files=files)
        out, mem = run(repo, c)
        self.assertEqual((out['result'], len(out['appended'])), ('reconciled', 1))

    def test_the_evaluator_literals(self):
        """TASK-034 AC4: one literal, two equal literals: the list; two that differ, none, an unclosed one, an item out
        of form: the empty list."""
        self.assertEqual(scope_reconcile.evaluator_from_workflow(WORKFLOW_TEXT), EVALUATOR)
        one = '\n'.join(EVAL_LINES)
        self.assertEqual(scope_reconcile.evaluator_from_workflow(one), EVALUATOR)
        differ = WORKFLOW_TEXT.replace("'tests/property/**']", "'tests/property/**', 'x/**']", 1)
        self.assertEqual(scope_reconcile.evaluator_from_workflow(differ), [])
        self.assertEqual(scope_reconcile.evaluator_from_workflow('jobs: none\n'), [])
        self.assertEqual(scope_reconcile.evaluator_from_workflow("EVALUATOR = ['a/**',\n"), [])
        self.assertEqual(scope_reconcile.evaluator_from_workflow("EVALUATOR = ['a/**', b]\n"), [])
        self.assertEqual(scope_reconcile.evaluator_from_workflow("EVALUATOR = []\n"), [])

    def test_the_fixed_paths(self):
        """TASK-034 AC4: the constitution's and the policy's paths are fixed in the module."""
        self.assertEqual(scope_reconcile.CONSTITUTION_PATH, 'docs/pre-genesis/constitution.md')
        self.assertEqual(scope_reconcile.POLICY_PATH, 'docs/specs/risk-rules-gov-aieos.md')

    def test_a_records_only_commit_is_exempt(self):
        """TASK-034 AC4 and TASK-034 AC6: a commit with no trailer changing only docs/Lessons is detected and exempt,
        with no event."""
        repo, p, c = world(['docs/Lessons/L-1.md'])
        out, mem = run(repo, c)
        self.assertEqual((out['detected'], out['exempt'], out['appended'], mem.calls), (True, True, [], []))


class TheContract(unittest.TestCase):
    def test_a_matching_hash_passes_the_write_set(self):
        """TASK-034 AC5 and TASK-034 AC8: the contract bytes hash to the last task.approved contract_hash, so a commit
        inside the write-set is not detected; the facts name the hash."""
        repo, p, c = world(['src/x.py'], trailer='AIEOS-Task: TASK-090')
        mem = Memory()
        approve(mem, 'TASK-090', CONTRACT)
        out, _ = run(repo, c, mem, {'TASK-090': {'contract_bytes': CONTRACT, 'write_set': ['src/x.py']}})
        self.assertEqual((out['detected'], out['appended']), (False, []))
        self.assertEqual(out['facts']['contracts'], {'TASK-090': hashlib.sha256(CONTRACT).hexdigest()})

    def test_no_approval_no_value_and_a_differing_hash_give_no_contract(self):
        """TASK-034 AC5: no task.approved event, no value and a hash that differs each leave the task out: "no
        contract", detected, one event; the facts say why."""
        for kind in ('no task.approved event', 'no value given', 'hash differs'):
            repo, p, c = world(['src/x.py'], trailer='AIEOS-Task: TASK-090')
            mem = Memory()
            if kind != 'no task.approved event':
                approve(mem, 'TASK-090', CONTRACT)
            given = {} if kind == 'no value given' else {
                'TASK-090': {'contract_bytes': CONTRACT + (b'x' if kind == 'hash differs' else b''),
                             'write_set': ['src/x.py']}}
            out, _ = run(repo, c, mem, given)
            self.assertIn({'ref': 'TASK-090', 'detail': 'no contract'}, out['uncovered'], kind)
            self.assertTrue(out['detected'])
            self.assertEqual(out['facts']['contracts'], {'TASK-090': kind})

    def test_the_last_task_approved_counts(self):
        """TASK-034 AC5: of two task.approved events, the last one's hash counts."""
        repo, p, c = world(['src/x.py'], trailer='AIEOS-Task: TASK-090')
        mem = Memory()
        approve(mem, 'TASK-090', b'old contract', 1)
        approve(mem, 'TASK-090', CONTRACT, 2)
        out, _ = run(repo, c, mem, {'TASK-090': {'contract_bytes': CONTRACT, 'write_set': ['src/x.py']}})
        self.assertFalse(out['detected'])
        out2, _ = run(repo, c, mem, {'TASK-090': {'contract_bytes': b'old contract', 'write_set': ['src/x.py']}})
        self.assertTrue(out2['detected'])

    def test_a_damaged_log_is_refused_log(self):
        """TASK-034 AC5: a log with findings, and a read_log that gives no bytes, are refused "log"."""
        repo, p, c = world(['src/x.py'], trailer='AIEOS-Task: TASK-090')
        mem = Memory()
        mem.log = b'not json\n'
        self.assertEqual(run(repo, c, mem)[0]['reason'], 'log')
        out = scope_reconcile.reconcile_scope('/state', '/repo', c, {'contracts': {}}, REC, NOW, read=repo,
                                              read_log=lambda root: 'text', append=Memory().append)
        self.assertEqual(out['reason'], 'log')

    def test_no_trailer_reads_no_log(self):
        """TASK-034 AC5: a commit with no trailer task does not read the log."""
        repo, p, c = world(['src/x.py'])

        def boom(root):
            raise AssertionError('the log was read')
        out = scope_reconcile.reconcile_scope('/state', '/repo', c, {'contracts': {}}, REC, NOW, read=repo,
                                              read_log=boom, append=Memory().append)
        self.assertEqual(out['result'], 'reconciled')


class TheCall(unittest.TestCase):
    def test_a_claims_error_is_a_stop(self):
        """TASK-034 AC6: claims' error gives a refusal "scope_drift" and no append."""
        repo, p, c = world(['src/x.py'])
        orig = scope_drift.claims
        try:
            scope_drift.claims = lambda inputs: {'events': [], 'detected': False, 'exempt': False, 'uncovered': [],
                                                 'error': 'an exception: X'}
            out, mem = run(repo, c)
        finally:
            scope_drift.claims = orig
        self.assertEqual((out['result'], out['reason'], mem.calls), ('refused', 'scope_drift', []))
        self.assertIn('an exception: X', out['findings'][0])

    def test_claims_is_called_once_with_the_facts(self):
        """TASK-034 AC6: claims gets exactly the commit, parents 1, the trailers, the paths, the contracts, the list,
        the rules, the evaluator list and the two fixed paths."""
        repo, p, c = world(['src/x.py', 'docs/a.md'], trailer='AIEOS-Task: TASK-090')
        seen = []
        orig = scope_drift.claims
        try:
            scope_drift.claims = lambda inputs: seen.append(inputs) or orig(inputs)
            run(repo, c)
        finally:
            scope_drift.claims = orig
        self.assertEqual(len(seen), 1)
        i = seen[0]
        self.assertEqual(set(i), set(scope_drift.INPUT_KEYS))
        self.assertEqual((i['commit'], i['parents'], i['trailer_tasks'], i['changed_paths']),
                         (c, 1, ['TASK-090'], ['src/x.py', 'docs/a.md']))
        self.assertEqual((i['evaluator'], i['constitution_path'], i['policy_path']),
                         (EVALUATOR, scope_reconcile.CONSTITUTION_PATH, scope_reconcile.POLICY_PATH))
        self.assertEqual(i['non_task'], scope_drift.non_task_list(POLICY_TEXT))

    def test_claims_gets_the_contracts_and_the_rules(self):
        """TASK-034 AC5 and TASK-034 AC6: claims gets the write set of a contract whose bytes hash to the task's last
        task.approved event, and the seven risk rules of the policy, in their order, with the floor's."""
        repo, p, c = world(['src/x.py'], trailer='AIEOS-Task: TASK-090')
        mem = Memory()
        approve(mem, 'TASK-090', CONTRACT)
        seen = []
        orig = scope_drift.claims
        try:
            scope_drift.claims = lambda inputs: seen.append(inputs) or orig(inputs)
            run(repo, c, mem, contracts={'TASK-090': {'contract_bytes': CONTRACT, 'write_set': ['src/x.py']}})
        finally:
            scope_drift.claims = orig
        self.assertEqual(len(seen), 1)
        self.assertEqual(seen[0]['contracts'], {'TASK-090': ['src/x.py']})
        self.assertEqual(seen[0]['risk_rules'], [
            {'match': ['docs/**', '*.md'], 'class': 'low'}, {'match': ['src/**', 'tests/**'], 'class': 'medium'},
            {'match': ['src/**', 'tests/**'], 'class': 'high'},
            {'match': ['docs/plan/**', 'docs/WORKING-RECORDS.md'], 'class': 'high'},
            {'match': ['**/contracts/**'], 'class': 'critical'},
            {'match': ['docs/pre-genesis/**', 'docs/specs/**'], 'class': 'critical'},
            {'match': ['.github/**'], 'class': 'critical'},
            {'match': list(scope_reconcile.FLOOR_PATHS), 'class': 'critical'}])


class TheAppend(unittest.TestCase):
    def test_appended_then_duplicate(self):
        """TASK-034 AC7: a claim is appended with no task_id and no fencing token; a rerun gives "duplicate"."""
        repo, p, c = world(['src/x.py'])
        out, mem = run(repo, c)
        eid = hashlib.sha256('\n'.join(('drift.detected', 'scope', c)).encode('utf-8')).hexdigest()
        self.assertEqual(out['appended'], [eid])
        self.assertEqual(mem.calls[0][3:], (None, None))
        self.assertEqual(records.check_log(mem.log).findings(), [])
        again, _ = run(repo, c, mem)
        self.assertEqual((again['result'], again['appended'], again['duplicate']), ('reconciled', [], [eid]))

    def test_a_conflict_no_result_and_an_exception_are_refused_append(self):
        """TASK-034 AC7: a rerun with other facts (a conflict), an object without a string result, and an exception are
        refused "append"."""
        repo, p, c = world(['src/x.py'])
        out, mem = run(repo, c)
        repo2, p2, c2 = world(['src/x.py', 'src/y.py'])
        self.assertEqual(c2, c)
        conflict, _ = run(repo2, c2, mem)
        self.assertEqual((conflict['result'], conflict['reason']), ('refused', 'append'))

        class NoResult:
            result = None
        for app in (lambda *a, **k: NoResult(), lambda *a, **k: 1 / 0):
            o = scope_reconcile.reconcile_scope('/state', '/repo', c, {'contracts': {}}, REC, NOW, read=repo,
                                                read_log=Memory().read_log, append=app)
            self.assertEqual((o['result'], o['reason']), ('refused', 'append'))


class TheResult(unittest.TestCase):
    def test_the_keys_and_the_facts(self):
        """TASK-034 AC8 and TASK-034 AC9: the result's keys, the facts' keys, sorted uncovered entries."""
        repo, p, c = world(['src/x.py'], trailer='AIEOS-Task: TASK-090\nAIEOS-Task: TASK-091')
        out, _ = run(repo, c)
        self.assertEqual(tuple(out), scope_reconcile.RESULT_KEYS)
        self.assertEqual(tuple(out['facts']), scope_reconcile.FACT_KEYS)
        self.assertEqual(out['facts']['rules'], 8)
        self.assertEqual(out['uncovered'], sorted(out['uncovered'], key=lambda u: (u['ref'], u['detail'])))
        self.assertEqual(out['facts']['contracts'], {'TASK-090': 'no task.approved event',
                                                     'TASK-091': 'no task.approved event'})

    def test_facts_are_none_on_a_log_or_base_stop(self):
        """TASK-034 AC8 (erratum E1, decision D-716): a refusal at the log read and one at the base read give facts
        None, although the base read was made in the first case."""
        repo, p, c = world(['src/x.py'], trailer='AIEOS-Task: TASK-090')
        mem = Memory()
        mem.log = b'not json\n'
        out, _ = run(repo, c, mem)
        self.assertEqual((out['reason'], out['facts']), ('log', None))
        files = dict(BASE_FILES)
        del files[scope_reconcile.POLICY_PATH]
        repo2, p2, c2 = world(['src/x.py'], parent_files=files)
        out2, _ = run(repo2, c2)
        self.assertEqual((out2['reason'], out2['facts']), ('base', None))

    def test_no_exception_escapes(self):
        """TASK-034 AC9: a read that raises, an argument whose methods raise, and odd inputs give results."""
        repo, p, c = world(['src/x.py'])

        def raises(*a):
            raise RuntimeError('x')
        out, _ = run(raises, c)
        self.assertEqual(out['result'], 'refused')

        class Weird(dict):
            def __iter__(self):
                raise RuntimeError('x')
        o = scope_reconcile.reconcile_scope('/s', '/r', c, Weird(contracts={}), REC, NOW, read=repo)
        self.assertEqual(o['reason'], 'argument')
        for odd in (None, 1, [], 'x', b'x'):
            o = scope_reconcile.reconcile_scope(odd, odd, odd, odd, odd, odd, read=repo)
            self.assertEqual(o['result'], 'refused')


def purity_findings(text):
    """What in a module's source breaks TASK-034 AC10: an import outside the allowed set, a call of a forbidden bare or
    attribute name, or an assert statement. Empty when nothing does."""
    tree = ast.parse(text)
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            names.update('%s.%s' % (node.module, a.name) for a in node.names)
    allowed = {'datetime', 'hashlib', 're', 'aieos_bootstrap.gitread', 'aieos_bootstrap.records',
               'aieos_bootstrap.scope_drift', 'aieos_bootstrap.writer'}
    bare = {n.func.id for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
    attrs = {n.func.attr for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}
    found = ['import %s' % n for n in sorted(names - allowed)]
    found += ['call %s' % n for n in ('open', 'eval', 'exec', 'compile', '__import__') if n in bare]
    found += ['call .%s' % n for n in ('write', 'now', 'utcnow', 'time', 'run', 'Popen', 'system', 'getenv',
                                       'import_module') if n in attrs]
    if 'assert ' in text:
        found.append('assert')
    return found


class Purity(unittest.TestCase):
    def test_imports_calls_and_docstring(self):
        """TASK-034 AC10 and TASK-034 AC11: the module imports only datetime, hashlib, re and gitread, records,
        scope_drift and writer; it calls no open, write, clock or process function; its docstring states B1, D1, L1
        and DEF-0030's caller."""
        text = SRC.read_text(encoding='utf-8')
        tree = ast.parse(text)
        self.assertEqual(purity_findings(text), [])
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                names.update('%s.%s' % (node.module, a.name) for a in node.names)
        self.assertEqual(names, {'datetime', 'hashlib', 're', 'aieos_bootstrap.gitread', 'aieos_bootstrap.records',
                                 'aieos_bootstrap.scope_drift', 'aieos_bootstrap.writer'})
        doc = ast.get_docstring(tree)
        for s in ('Reading B1 (proposed', 'Departure D1', 'Limit L1', "DEF-0030's caller"):
            self.assertIn(s, doc)

    def test_a_failing_purity_check_is_seen(self):
        """TASK-034 AC11 and TASK-228 AC5 (DEF-0061 t5): the check the test above runs finds each kind of fault in a
        source that has it (a negative control over the same function)."""
        self.assertEqual(purity_findings('import os\n'), ['import os'])
        self.assertEqual(purity_findings('from aieos_bootstrap import governor\n'),
                         ['import aieos_bootstrap.governor'])
        self.assertEqual(purity_findings('open("x")\n'), ['call open'])
        self.assertEqual(purity_findings('x.now()\n'), ['call .now'])
        self.assertEqual(purity_findings('assert x\n'), ['assert'])
        self.assertEqual(purity_findings('import re\n'), [])


def tree_of(repo, cid):
    """The root tree id of a stand-in commit."""
    return repo.objects[cid].decode('utf-8').split('\n')[0].split()[1]


def sub(repo, tid, name):
    """The id of the entry name in the stand-in tree tid."""
    return [e[2] for e in repo.trees[tid] if e[1] == name.encode('utf-8')][0]


def edit(repo, tid, fn):
    """Replace the entries of the stand-in tree tid by fn(a copy of them, each [mode, name bytes, hex id]); the id stays
    (the stand-in answers by id)."""
    repo.trees[tid] = fn([list(e) for e in repo.trees[tid]])


def refused_base(test, repo, c, label):
    out, mem = run(repo, c)
    test.assertEqual((out['result'], out['reason'], mem.calls), ('refused', 'base', []), (label, out))
    return out


class Hardening(unittest.TestCase):
    """TASK-035 (DEF-0061): the stricter base read and append."""

    def test_a_name_listed_twice_is_refused_base(self):
        """TASK-035 AC1: a walked element listed twice, and a sibling listed twice, in one listing are refused "base";
        distinct names run as before."""
        repo, p, c = world(['src/x.py'])
        root = tree_of(repo, p)
        edit(repo, root, lambda es: es + [e for e in es if e[1] == b'docs'])
        out = refused_base(self, repo, c, 'walked twice')
        self.assertIn('twice', out['findings'][0])
        repo2, p2, c2 = world(['src/x.py'])
        root2 = tree_of(repo2, p2)
        edit(repo2, root2, lambda es: es + [e for e in es if e[1] == b'README.md'])
        refused_base(self, repo2, c2, 'sibling twice')
        repo3, p3, c3 = world(['src/x.py'])
        self.assertEqual(len(run(repo3, c3)[0]['appended']), 1)

    def test_any_name_is_kept_and_never_equals_a_walked_element(self):
        """TASK-229 AC2 (TASK-035 AC2 as amended, DEF-0061 L2): a sibling whose name holds a tab, a newline, a carriage
        return, another control character, a double quote, a backslash, bytes that are not UTF-8, or the text of a whole
        listing line, is kept: the run is as without it, and the facts name the real policy blob (a NUL cannot be in a
        raw name: it ends the name); a walked element's name with double quotes around it is not that element (the
        element is missing)."""
        fake = b'a\n040000 tree ' + oid('f').encode('ascii') + b'\tdocs'
        for bad in (b're\tad.md', b're\x01ad.md', b're\x7fad.md', b're\rad.md', b'a\nb.md',
                    b'"\\303\\244.md"', b'\xff\xfe.md', b'back\\slash', fake):
            repo, p, c = world(['src/x.py'])
            root = tree_of(repo, p)
            edit(repo, root, lambda es, b=bad: es + [['100644', b, oid('x')]])
            out, mem = run(repo, c)
            self.assertEqual((out['result'], len(out['appended'])), ('reconciled', 1), (bad, out))
            self.assertEqual(out['facts']['policy_blob'], oid('blob', 'risk-rules-gov-aieos.md',
                                                              repr(POLICY_TEXT.encode('utf-8'))), bad)
        repo2, p2, c2 = world(['src/x.py'])
        root2 = tree_of(repo2, p2)
        edit(repo2, root2, lambda es: [[m, b'"docs"' if n == b'docs' else n, i] for m, n, i in es])
        out2 = refused_base(self, repo2, c2, 'quoted walked element')
        self.assertIn('missing', out2['findings'][0])

    def test_a_raw_entry_out_of_form_is_refused_base(self):
        """TASK-229 AC3: an entry with no space, no NUL, a short id, a mode that is not octal, an empty name or a "/" in
        its name is refused "base" with no event."""
        tid_hex = oid('t')
        bad_tails = (b'100644nospace', b'100644 noterminator', b'100644 name\0' + bytes.fromhex(tid_hex)[:5],
                     b'10x644 name\0' + bytes.fromhex(tid_hex), b'100644 \0' + bytes.fromhex(tid_hex),
                     b'100644 a/b\0' + bytes.fromhex(tid_hex))
        for tail in bad_tails:
            repo, p, c = world(['src/x.py'])
            repo.extra[tree_of(repo, p)] = tail
            out = refused_base(self, repo, c, repr(tail))
            self.assertIn('out of form', out['findings'][0], tail)
        repo2, p2, c2 = world(['src/x.py'])
        self.assertEqual(repo2.raw(tree_of(repo2, p2)).count(b'\0'), len(repo2.trees[tree_of(repo2, p2)]))

    def test_a_walked_elements_mode_must_fit_its_type(self):
        """TASK-035 AC3: a symbolic link at the policy's path and at the workflow's path, the docs tree element with a
        blob's mode or a submodule mode, and a legacy 100664 are refused "base"; 100755 for the blob and a sibling
        symbolic link run as before."""
        def specs(repo, p):
            return sub(repo, sub(repo, tree_of(repo, p), 'docs'), 'specs')

        def workflows(repo, p):
            return sub(repo, sub(repo, tree_of(repo, p), '.github'), 'workflows')

        def blobs(mode):
            # every blob entry of the tree gets the mode
            return lambda es: [[mode if m == '100644' else m, n, i] for m, n, i in es]

        def docs_mode(mode):
            # the docs entry by name, whatever the listing's order (review finding P6)
            return lambda es: [[mode if n == b'docs' else m, n, i] for m, n, i in es]
        # TASK-229: the raw form carries the mode only; the type is derived from it (040000 tree, 160000 commit, every
        # other mode blob), so a tree element with a blob or a submodule mode is refused for its type
        cases = (('symbolic link', lambda r, p: edit(r, specs(r, p), blobs('120000')), 'mode'),
                 ('workflow symbolic link', lambda r, p: edit(r, workflows(r, p), blobs('120000')), 'mode'),
                 ('tree with a blob mode', lambda r, p: edit(r, tree_of(r, p), docs_mode('100644')),
                  'is a blob, not a tree'),
                 ('submodule mode', lambda r, p: edit(r, tree_of(r, p), docs_mode('160000')),
                  'is a commit, not a tree'),
                 ('legacy 100664', lambda r, p: edit(r, specs(r, p), blobs('100664')), 'mode'))
        for label, change, said in cases:
            repo, p, c = world(['src/x.py'])
            change(repo, p)
            out = refused_base(self, repo, c, label)
            self.assertIn(said, out['findings'][0], label)
        repo, p, c = world(['src/x.py'])
        edit(repo, specs(repo, p), blobs('100755'))
        self.assertEqual(run(repo, c)[0]['result'], 'reconciled')
        repo2, p2, c2 = world(['src/x.py'])
        edit(repo2, tree_of(repo2, p2), blobs('120000'))
        self.assertTrue(any(e[0] == '120000' for e in repo2.trees[tree_of(repo2, p2)]))
        self.assertEqual(run(repo2, c2)[0]['result'], 'reconciled')

    def test_a_walked_element_of_another_type_than_its_mode_is_refused_base(self):
        """TASK-229 AC2 (DEF-0061 L2, 229a F1): each walked element's type is read with "cat-file -t <id>" and must
        be the one its place needs: a final element of the mode 100644 that names a tree or a commit, and an element
        of the mode 040000 that names a commit or a blob, are refused "base" with no event; a failed or an
        out-of-form answer of the type read is refused too (an answer that does not end in exactly one line feed
        is out of form); the root tree's type is read first and must be a tree (a parent commit whose tree line
        names a commit is refused); a run with the right types reads the type of the root and of each element
        once."""
        def blob_id(repo, p):
            specs = sub(repo, sub(repo, tree_of(repo, p), 'docs'), 'specs')
            return sub(repo, specs, scope_reconcile.POLICY_PATH.rsplit('/', 1)[1])

        cases = (('final names a tree', lambda r, p: r.kinds.update({blob_id(r, p): 'tree'}), 'type tree, not a blob'),
                 ('final names a commit', lambda r, p: r.kinds.update({blob_id(r, p): 'commit'}),
                  'type commit, not a blob'),
                 ('middle names a commit', lambda r, p: r.kinds.update({sub(r, tree_of(r, p), 'docs'): 'commit'}),
                  'type commit, not a tree'),
                 ('middle names a blob', lambda r, p: r.kinds.update({sub(r, tree_of(r, p), 'docs'): 'blob'}),
                  'type blob, not a tree'))
        for label, change, said in cases:
            repo, p, c = world(['src/x.py'])
            change(repo, p)
            out = refused_base(self, repo, c, label)
            self.assertIn(said, out['findings'][0], label)
        repo, p, c = world(['src/x.py'])
        self.assertEqual(run(repo, c)[0]['result'], 'reconciled')
        self.assertIn(['cat-file', '-t', blob_id(repo, p)], repo.reads)
        self.assertEqual(sum(1 for r in repo.reads if r[:2] == ['cat-file', '-t']), 7)
        type_reads = [r for r in repo.reads if r[:2] == ['cat-file', '-t']]
        self.assertEqual(type_reads[0], ['cat-file', '-t', tree_of(repo, p)])
        repo3, p3, c3 = world(['src/x.py'])
        root3 = tree_of(repo3, p3)
        repo3.kinds[root3] = 'commit'
        out3 = refused_base(self, repo3, c3, 'root names a commit')
        self.assertEqual(out3['findings'][0], 'base: the tree %s of the parent commit %s is an object of the type '
                                              'commit, not a tree' % (root3, p3), out3)
        # an answer without its one line feed, or with two, is out of form: with the former check this run reconciled
        for label, edit_out in (('no line feed', lambda o: o.rstrip(b'\n')), ('two line feeds', lambda o: o + b'\n')):
            repo4, p4, c4 = world(['src/x.py'])
            orig4 = repo4.__call__

            def no_lf(repo_, args, *rest, orig4=orig4, edit_out=edit_out):
                r = orig4(repo_, args)
                return dict(r, out=edit_out(r['out'])) if args[:2] == ['cat-file', '-t'] else r
            out4, mem4 = run(no_lf, c4)
            self.assertEqual((out4['result'], out4['reason'], mem4.calls), ('refused', 'base', []), label)
            want4 = 'base: cat-file -t %s gave an answer out of form' % tree_of(repo4, p4)
            self.assertEqual(out4['findings'][0], want4, label)
        for bad in ({'exit': 128, 'out': b'', 'err': b'fatal', 'error': None},
                    {'exit': 0, 'out': b'blob\nmore\n', 'err': b'', 'error': None},
                    {'exit': 0, 'out': b'', 'err': b'', 'error': None}):
            repo2, p2, c2 = world(['src/x.py'])
            orig = repo2.__call__

            def answer(repo_, args, *rest, orig=orig, bad=bad):
                return bad if args[:2] == ['cat-file', '-t'] else orig(repo_, args)
            out2, mem2 = run(answer, c2)
            self.assertEqual((out2['result'], out2['reason'], mem2.calls), ('refused', 'base', []), bad)

    def test_a_short_id_inside_the_data_is_read_with_the_fixed_width(self):
        """TASK-229 AC3 (229a F4): the raw form has no length field, so an id that is short with more entries after
        it is read with the fixed width: the next entry's bytes are taken as the rest of the id, and what is left
        is too short to be an entry, so the listing is refused "base" as out of form, with no event."""
        repo, p, c = world(['src/x.py'])
        root = tree_of(repo, p)
        half = bytes.fromhex(oid('t'))[:5]
        repo.extra[root] = b'100644 aa\0' + half + b'100644 zz\0' + bytes.fromhex(oid('u'))
        out = refused_base(self, repo, c, 'short id inside')
        self.assertEqual(out['findings'][0], 'base: an entry of the listing of tree %s is out of form' % root, out)

    def test_a_returned_event_out_of_form_is_refused_append(self):
        """TASK-035 AC4: claims returning an event that is not a mapping, an event without event_id, one without payload,
        or events that are not a list, gives a refusal "append" and no append call."""
        repo, p, c = world(['src/x.py'])
        orig = scope_drift.claims
        for events in (['not a mapping'], [{'payload': {}}], [{'event_id': 'e1'}], 'not a list'):
            try:
                scope_drift.claims = lambda inputs, ev=events: {'events': ev, 'detected': True, 'exempt': False,
                                                                'uncovered': [], 'error': None}
                out, mem = run(repo, c)
            finally:
                scope_drift.claims = orig
            self.assertEqual((out['result'], out['reason'], mem.calls), ('refused', 'append', []), events)
            self.assertIn('out of form', out['findings'][0])

    def test_a_good_event_then_one_out_of_form(self):
        """TASK-035 AC4 (review finding P1; TASK-034 AC7 and AC9): claims returning a good event and then one out of form
        gives a refusal "append" after exactly one append call, with the good event's id in appended."""
        repo, p, c = world(['src/x.py'])
        orig = scope_drift.claims
        try:
            scope_drift.claims = lambda inputs: (lambda r: dict(r, events=list(r['events']) + [{'payload': {}}]))(
                orig(inputs))
            out, mem = run(repo, c)
        finally:
            scope_drift.claims = orig
        good = hashlib.sha256('\n'.join(('drift.detected', 'scope', c)).encode('utf-8')).hexdigest()
        self.assertEqual((out['result'], out['reason'], len(mem.calls)), ('refused', 'append', 1), out)
        self.assertEqual(out['appended'], [good])
        self.assertIn('out of form', out['findings'][0])

    def test_the_docstring_states_r1_and_l2(self):
        """TASK-035 AC5 (as amended by TASK-229 AC5): the docstring states limit L2 as closed by the raw tree read,
        reading R1 as no longer relied on (and unprobed), B1, D1, L1 and DEF-0030's caller, and no longer says that Git
        prints names unquoted."""
        doc = ast.get_docstring(ast.parse(SRC.read_text(encoding='utf-8')))
        for s in ('Reading R1 (the implementer\'s, unprobed', 'is no longer relied on', 'Limit L2',
                  'is closed by TASK-229', 'cat-file tree <id>', 'Reading B1 (proposed', 'Departure D1', 'Limit L1',
                  "DEF-0030's caller", 'listed twice'):
            self.assertIn(s, doc)
        self.assertNotIn('prints names unquoted', doc)

    def test_forty_hex_object_ids(self):
        """TASK-035 AC6 (DEF-0061 t4): a stand-in repository whose object ids are 40 hex characters (the form of this
        repository) runs as one with 64-hex ids: a change under src/ is a claim."""
        global oid
        old = oid
        try:
            oid = lambda *parts: old(*parts)[:40]  # noqa: E731
            repo, p, c = world(['src/x.py'])
        finally:
            oid = old
        self.assertEqual((len(p), len(c)), (40, 40))
        out, mem = run(repo, c)
        self.assertEqual((out['result'], len(out['appended'])), ('reconciled', 1), out)
        self.assertEqual(len(out['facts']['policy_blob']), 40)

    def test_matching_bytes_with_a_path_outside_the_write_set_is_a_claim(self):
        """TASK-035 AC6 (DEF-0061 t3): contract bytes whose hash matches, with a changed path outside the write-set,
        give a detected commit and one appended event."""
        repo, p, c = world(['src/y.py'], trailer='AIEOS-Task: TASK-090')
        mem = Memory()
        approve(mem, 'TASK-090', CONTRACT)
        out, _ = run(repo, c, mem, {'TASK-090': {'contract_bytes': CONTRACT, 'write_set': ['src/x.py']}})
        self.assertEqual(out['facts']['contracts'], {'TASK-090': hashlib.sha256(CONTRACT).hexdigest()})
        self.assertEqual((out['detected'], len(out['appended'])), (True, 1), out)

    def test_a_write_path_without_a_folder_is_the_file_at_the_root(self):
        """TASK-401 AC2: under the write set x.py a commit of the task that changes x.py at the root is not detected,
        and one that changes that name in a folder or in other letters is, with one appended event."""
        for path, want in (('x.py', False), ('src/x.py', True), ('X.py', True)):
            repo, p, c = world([path], trailer='AIEOS-Task: TASK-090')
            mem = Memory()
            approve(mem, 'TASK-090', CONTRACT)
            out, _ = run(repo, c, mem, {'TASK-090': {'contract_bytes': CONTRACT, 'write_set': ['x.py']}})
            self.assertEqual((out['result'], out['detected'], len(out['appended'])), ('reconciled', want, int(want)),
                             (path, out))

    def test_a_mixed_trailer_passes_no_trailer_task(self):
        """TASK-035 AC6 (DEF-0061 t5): one trailer in form and one out of form pass no trailer task: the commit is
        detected and named "trailer out of form"."""
        repo, p, c = world(['src/x.py'], trailer='AIEOS-Task: TASK-090\nAIEOS-Task: nonsense')
        seen = []
        orig = scope_drift.claims
        try:
            scope_drift.claims = lambda inputs: seen.append(inputs) or orig(inputs)
            out, _ = run(repo, c)
        finally:
            scope_drift.claims = orig
        self.assertEqual(seen[0]['trailer_tasks'], [])
        self.assertTrue(out['detected'])
        self.assertIn({'ref': c, 'detail': 'trailer out of form'}, out['uncovered'])

    def test_facts_are_a_mapping_after_a_claims_or_an_append_refusal(self):
        """TASK-035 AC6 (DEF-0061 t5; TASK-034 AC8 as amended by erratum E1): after a claims refusal and after an append
        refusal, facts is the mapping of the facts used."""
        repo, p, c = world(['src/x.py'])
        orig = scope_drift.claims
        try:
            scope_drift.claims = lambda inputs: {'events': [], 'detected': False, 'exempt': False, 'uncovered': [],
                                                 'error': 'an exception: X'}
            out, _ = run(repo, c)
        finally:
            scope_drift.claims = orig
        self.assertEqual(out['reason'], 'scope_drift')
        self.assertEqual(tuple(out['facts']), scope_reconcile.FACT_KEYS)

        def raises(*a, **k):
            raise RuntimeError('x')
        o = scope_reconcile.reconcile_scope('/state', '/repo', c, {'contracts': {}}, REC, NOW, read=repo,
                                            read_log=Memory().read_log, append=raises)
        self.assertEqual(o['reason'], 'append')
        self.assertEqual(tuple(o['facts']), scope_reconcile.FACT_KEYS)
        self.assertEqual(o['facts']['parent'], p)


class MergesAndEventIds(unittest.TestCase):
    """TASK-228 (DEF-0061 L1 and P7)."""

    def _merge(self, paths, trailer=None, second_files=None):
        repo = Repo()
        p = repo.commit('P', [], BASE_FILES, ['README.md'])
        q = repo.commit('Q', [p], BASE_FILES if second_files is None else second_files, ['src/q.py'])
        m = repo.commit('M', [p, q], {'README.md': 'm\n'}, paths, trailer)
        return repo, p, q, m

    def test_a_merge_with_a_change_outside_the_list_is_a_claim(self):
        """TASK-228 AC1 (DEF-0061 L1): a merge is read once with the two-id form naming its first parent, the policy and
        the workflow are read at that parent, and the change is appended once."""
        loose = dict(BASE_FILES, **{scope_reconcile.POLICY_PATH: POLICY_TEXT.replace('docs/Lessons/**', 'src/**')})
        repo, p, q, m = self._merge(['src/x.py', 'docs/History/a.md'], second_files=loose)
        out, mem = run(repo, m)
        self.assertEqual((out['result'], out['uncovered'], len(out['appended'])), ('reconciled', [], 1), out)
        self.assertEqual(out['facts']['parent'], p)
        self.assertEqual(mem.calls[0][1], {'paths': ['src/x.py'], 'entities': []})
        self.assertEqual([r for r in repo.reads if r[0] == 'diff-tree'], [gitread.DIFF_PARENT + [p, m]])
        self.assertNotIn(['cat-file', '-p', q], repo.reads)
        self.assertNotIn(['cat-file', '-p', tree_of(repo, q)], repo.reads)

    def test_a_merge_held_exempt_or_without_a_path(self):
        """TASK-228 AC1: a merge held by its approved contract is not detected, a records-only merge is exempt, a merge
        with no path against its first parent is "no changed path", and none appends."""
        repo, p, q, m = self._merge(['src/x.py'], trailer='AIEOS-Task: TASK-090')
        mem = Memory()
        approve(mem, 'TASK-090', CONTRACT)
        out, _ = run(repo, m, mem, {'TASK-090': {'contract_bytes': CONTRACT, 'write_set': ['src/x.py']}})
        self.assertEqual((out['result'], out['detected'], out['appended']), ('reconciled', False, []), out)
        repo2, p2, q2, m2 = self._merge(['docs/History/a.md'])
        out2, mem2 = run(repo2, m2)
        self.assertEqual((out2['detected'], out2['exempt'], mem2.calls), (True, True, []), out2)
        repo3, p3, q3, m3 = self._merge([])
        out3, mem3 = run(repo3, m3)
        self.assertEqual((out3['uncovered'], mem3.calls), ([{'ref': m3, 'detail': 'no changed path'}], []))

    def test_a_failed_merge_read_is_refused_git(self):
        """TASK-228 AC1: a merge whose two-id read fails is refused "git" with no event."""
        repo, p, q, m = self._merge(['src/x.py'])
        del repo.paths[m]
        out, mem = run(repo, m)
        self.assertEqual((out['result'], out['reason'], mem.calls), ('refused', 'git', []), out)

    def test_the_two_id_form_is_pinned(self):
        """TASK-228 AC2 (DEF-0061 L1): gitread accepts the one two-id diff-tree form (DIFF_PARENT and two ids), and
        refuses DIFF_PARENT with one id, with three, with a name that is no id, with a "--" separator, and the "--root"
        form with two ids."""
        self.assertEqual(gitread.DIFF_PARENT, ['diff-tree', '--no-commit-id', '--name-only', '-r', '--no-renames',
                                               '--no-ext-diff', '--no-textconv', '-z'])
        repo = str(SRC.parent)
        a, b = 'a' * 40, 'b' * 64
        self.assertIsNone(gitread.form_error(repo, gitread.DIFF_PARENT + [a, b], 30))
        for args in (gitread.DIFF_PARENT + [a], gitread.DIFF_PARENT + [a, a, a], gitread.DIFF_PARENT + ['HEAD', a],
                     gitread.DIFF_PARENT + [a, 'HEAD'], gitread.DIFF_PARENT + ['--', a],
                     gitread.DIFF_TREE + [a, a]):
            self.assertEqual(gitread.form_error(repo, args, 30), 'args are not the fixed form of diff-tree', args)

    def test_an_event_id_whose_text_conversion_raises_does_not_escape(self):
        """TASK-228 AC4 (DEF-0061 P7): claims returning an event whose id raises on conversion to text gives a refusal
        "append" that names the id by its type, whether the append raises or the writer answers "conflict"."""
        class Bad:
            def __str__(self):
                raise RuntimeError('no text')

            __repr__ = __str__

        class Conflict:
            result = 'conflict'
        repo, p, c = world(['src/x.py'])
        orig = scope_drift.claims
        for app in (lambda *a, **k: 1 / 0, lambda *a, **k: Conflict()):
            try:
                scope_drift.claims = lambda inputs: {'events': [{'event_id': Bad(), 'payload': {}}], 'detected': True,
                                                     'exempt': False, 'uncovered': [], 'error': None}
                out = scope_reconcile.reconcile_scope('/state', '/repo', c, {'contracts': {}}, REC, NOW, read=repo,
                                                      read_log=Memory().read_log, append=app)
            finally:
                scope_drift.claims = orig
            self.assertEqual((out['result'], out['reason']), ('refused', 'append'), out)
            self.assertIn('an id of type Bad', out['findings'][0])


class Naming(unittest.TestCase):
    def test_every_test_names_its_criteria(self):
        """TASK-034 AC14, TASK-035 AC7 and TASK-176 AC6 (as amended by TASK-228 AC5, TASK-229 AC5, TASK-384 AC1 and
        TASK-401 AC2): every test function of this module names "TASK-034 ACn", "TASK-035 ACn", "TASK-176 ACn",
        "TASK-228 ACn", "TASK-229 ACn", "TASK-384 ACn" or "TASK-401 ACn" (at least one) in its own docstring, and no
        other task's AC in qualified form."""
        # The loaded classes' docstrings are read, not this file (TASK-034 AC14: the tests open only package sources).
        tests = [(cls.__name__, name, getattr(cls, name).__doc__ or '') for cls in list(globals().values())
                 if isinstance(cls, type) and issubclass(cls, unittest.TestCase) for name in vars(cls)
                 if name.startswith('test_')]
        self.assertGreater(len(tests), 20)
        for cls_name, name, doc in tests:
            named = set(re.findall(r'(TASK-\d+) AC', doc))
            self.assertTrue(named, (cls_name, name))
            self.assertLessEqual(named, {'TASK-034', 'TASK-035', 'TASK-176', 'TASK-228', 'TASK-229', 'TASK-384',
                                         'TASK-401'}, (cls_name, name))


if __name__ == '__main__':
    unittest.main()
