"""TASK-366 (DEF-0132): the status CI_CLASS_VERIFIED comes only from the CI answers this run of the command read, and
P-CRED only from the evaluation policy (specification 7 section 3; D-11795). Stand-ins only; no process or network."""
from unittest import mock
import copy
import datetime
import hashlib
import pathlib
import types
import unittest

from aieos_bootstrap import ci_read
from aieos_bootstrap import decision_replay
from aieos_bootstrap import evaluate_command
from aieos_bootstrap import evaluation
from aieos_bootstrap import eventlog
from aieos_bootstrap import governor
from aieos_bootstrap import records

# The stand-ins below, up to CI_CONTRACT, are those of test_evaluation.py (a test imports no other test).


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


def _tree_oid(text):
    return hashlib.sha1(text.encode('utf-8'), usedforsecurity=False).hexdigest()


def _tree_build(paths, objects, modes=None):
    modes = modes or {}
    files = {}
    folders = {}
    for p in sorted(paths):
        head, sep, rest = p.partition('/')
        if sep:
            folders.setdefault(head, set()).add(rest)
        else:
            files[head] = modes.get(p, '100644')
    lines = []
    for name, mode in files.items():
        kind = 'commit' if mode == '160000' else 'blob'
        lines.append((name, '%s %s %s\t%s' % (mode, kind, _tree_oid('blob ' + name + mode), name)))
    for name, inner in folders.items():
        sub = _tree_build(set(inner), objects, {q: modes[name + '/' + q] for q in inner if (name + '/' + q) in modes})
        lines.append((name, '040000 tree %s\t%s' % (sub, name)))
    text = ''.join(line + '\n' for _, line in sorted(lines))
    tree = _tree_oid('tree ' + text)
    objects[tree] = text.encode('utf-8')
    return tree


def snapshots(commits, modes=None):
    trees = {}
    objects = {}
    own = {oid: (parent, paths) for oid, parent, paths in commits}
    held = {}

    def state_of(oid):
        if oid not in own:
            return set()
        if oid not in held:
            parent, paths = own[oid]
            held[oid] = state_of(parent) | set(paths)
        return held[oid]
    for oid in own:
        trees[oid] = _tree_build(state_of(oid), objects, modes)
    return trees, objects


ROOT = pathlib.Path(__file__).resolve().parents[2]


FS_ROOT = str(ROOT / 'no-such-state-root')


REPO = str(ROOT)


TREE = 'b' * 40


TASK = 'TASK-027'


REC = 'aieos-core'


NOW = datetime.datetime(2026, 10, 12, 10, 0, 0, tzinfo=datetime.timezone.utc)


CONTRACT = b'task: TASK-027\n'


CHASH = hashlib.sha256(CONTRACT).hexdigest()


DECLARED = {'intent_versions': {'SPEC-001': 'v1'}, 'retries': 2}


MINE = 'Do the task\n\nThe body.\n\nAIEOS-Task: TASK-027\n'


PLAIN = 'Records\n\nThe body.\n'


FENCE = {'epoch': 'e0', 'counter': 1}


H1 = datetime.timedelta(hours=1)


def cid(n):
    return '%040x' % n


def ok(out):
    return {'exit': 0, 'out': out, 'err': b'', 'error': None}


def commit_bytes(parents, message, tree=TREE):
    head = 'tree %s\n' % tree + ''.join('parent %s\n' % p for p in parents)
    head += 'author Tester <tester> 1700000000 +0000\ncommitter Tester <tester> 1700000000 +0000\n\n'
    return (head + message).encode('utf-8')


class Repo:
    """A stand-in for gitread.run: commits from a table {id: (parents, message, paths)}; ``fail`` maps (form, id) to
    the result (or exception) given instead, the form being "cat-file" or "diff-tree". Since TASK-192 it also answers
    "cat-file -t" and "cat-file tree" for the trees of the commits (each commit's tree holds its own paths and its first
    parent's, every path a regular file; ``modes`` maps a path to another mode text, as '120000' or '160000')."""

    def __init__(self, table, fail=None, modes=None):
        self.table = table
        self.fail = fail or {}
        self.calls = []
        self.trees, self.objects = snapshots(
            [(oid, (parents[0] if parents else None), paths) for oid, (parents, _, paths) in table.items()], modes)

    def __call__(self, repo, args, *rest):
        self.calls.append(list(args))
        key = (args[0], args[-1])
        if key in self.fail:
            given = self.fail[key]
            if isinstance(given, BaseException):
                raise given
            return given
        if args[0] == 'cat-file' and args[-1] in self.objects:
            held = self.objects[args[-1]]
            return ok(b'tree\n' if args[1] == '-t' else _raw_tree(held) if args[1] == 'tree' else held)
        parents, message, paths = self.table[args[-1]]
        if args[0] == 'cat-file':
            return ok(b'commit\n' if args[1] == '-t' else commit_bytes(parents, message, self.trees[args[-1]]))
        return ok(b''.join(p.encode('utf-8') + b'\0' for p in paths))


def chain():
    """Main's commit cid(1) (no trailer), then two task commits cid(2) and cid(3)."""
    return {cid(1): ([], PLAIN, ['docs/a.md']),
            cid(2): ([cid(1)], MINE, ['src/x.py', 'tests/unit/test_x.py']),
            cid(3): ([cid(2)], MINE, ['src/x.py'])}


PATHS = ['src/x.py', 'tests/unit/test_x.py']


class Log:
    """A stand-in writer: read_log gives the bytes, append decides with eventlog.append (no lease) and keeps the line."""

    def __init__(self, log=b''):
        self.log = log
        self.appends = []
        self.reads = 0

    def read_log(self, root):
        self.reads += 1
        return self.log

    def append(self, root, event_type, payload, event_id, appended_at, recorder, task_id=None, fencing_token=None):
        self.appends.append((root, event_type, payload, event_id, appended_at, recorder, task_id, fencing_token))
        r = eventlog.append(self.log, event_type, payload, event_id, appended_at, task_id=task_id,
                            fencing_token=fencing_token, recorder=recorder)
        if r.result == 'appended':
            self.log += r.line
        return r

    def add(self, event_type, payload, event_id, task_id=TASK, fencing_token=None, lease=None):
        r = eventlog.append(self.log, event_type, payload, event_id, NOW, task_id=task_id, fencing_token=fencing_token,
                            lease=lease)
        assert r.result == 'appended', (r.result, r.findings)
        self.log += r.line
        return self


def approved(log, chash=CHASH, eid='approved-1'):
    return log.add('task.approved', {'contract_version': 'v1', 'contract_hash': chash, 'approval_record': 'rec-a'}, eid)


def submitted(log, commit, eid='submitted-1'):
    return log.add('task.submitted', {'commit': commit, 'compensating': False}, eid,
                   fencing_token=FENCE, lease={'task_id': TASK, 'fencing_token': FENCE, 'expires_at': NOW + H1})


def base_log(commit=None):
    return submitted(approved(Log()), commit or cid(3))


def values(**changes):
    v = {
        'contract': {'traces_to': ['SPEC-001'], 'risk': 'high', 'owner_kept_act': False, 'verification_plan': ['G0', 'G1']},
        'changed_paths': list(PATHS),
        'risk_rules': [{'id': 'R2', 'match': ['src/**', 'tests/**'], 'class': 'medium'}],
        'owner_kept_rules': [{'id': 'OPS-002', 'match': ['docs/pre-genesis/measurement-protocol.md']}],
        'articles': [{'id': 'INV-002', 'scope': ['src/**'], 'evidence_required': ['ai_review']}],
        'default_profiles': {'high': [{'dimension': 'functional', 'evidence_types': ['unit_test']}]},
        'requirement_profiles': [],
        'delegation': True,
        'evidence_comparison': {'weakens': False},
        'auto_accept': {},
        'policy_version': 'v2', 'level_version': 'v1', 'ruleset_version': 'v1',
    }
    v.update(changes)
    return v


def record(rid, **changes):
    r = {'record_id': rid, 'fact_kind': 'observation', 'source_class': 'deterministic_tool_external_ci',
         'recorder': 'ci', 'subject': TASK, 'gate': 'G1', 'outcome': 'pass', 'commit': cid(3),
         'intent_versions': {'SPEC-001': 'v1'}}
    r.update(changes)
    return r


def run(log=None, git=None, **kw):
    log = log if log is not None else base_log()
    repo = git if git is not None else Repo(chain())
    args = dict(root=FS_ROOT, repo=REPO, task_id=TASK, contract_bytes=CONTRACT, declared=DECLARED, values=values(),
                extra_records=[], recorder=REC, now=NOW, read=repo, read_log=log.read_log, append=log.append)
    args.update(kw)
    return evaluation.evaluate_task(**args), log, repo


REFUSED = {'result': 'refused', 'reason': 'status', 'run': None, 'jobs': None}


CI_CONTRACT = b'task: TASK-027\nverification_plan:\n  - {gate: G1, check: build}\n'
P_CRED = 'p_cred: {result: PASS, record: docs/measurements/made-up.md}'
STATUS = {'P-CRED': 'PASS', 'CI_CLASS_VERIFIED': 'PASS'}


def gate_record(rid='r-gate', **changes):
    r = record(rid, recorder=REC, ci_run={'run_id': '47', 'job_id': '91', 'step': '3'})
    r.update(changes)
    return r


def answered(head=cid(3), result='read', run_id=47):
    """The answer of one read of a run, the form of ci_read's."""
    if result != 'read':
        return dict(REFUSED)
    return {'result': 'read', 'reason': None, 'run': {
        'id': run_id,'head_sha': head, 'head_branch': 'task/' + TASK, 'event': 'push',
        'path': '.github/workflows/aieos-checks.yml', 'run_attempt': 1, 'status': 'completed', 'conclusion': 'success'},
        'jobs': [{'id': 91, 'name': 'checks', 'conclusion': 'success',
                  'steps': [{'number': 3, 'name': 'G1 build', 'conclusion': 'success'}]}]}


def fetched(head=cid(3), result='read', run_id=47):
    value = ci_read.fetch_value(run_id, answered(head, result, run_id))
    return {'record_id': ci_read.fetch_record_id(value), 'fact_kind': 'observation',
            'source_class': 'deterministic_tool_local', 'recorder': REC, 'subject': TASK,
            'evidence_type': 'ci_fetch', 'ci_fetch': value}


ANSWER = answered()


def judged(logged, ids, levels=True, status=STATUS, stand_id=None, extra=(), gate=True, **record_changes):
    """One evaluate_task call over a log holding the ci_fetch records of logged; (out, the statuses the governor was
    given, the decision payload). stand_id is the _record_id of the stand-in governor; gate False leaves the external CI
    record out of the log."""
    log = approved(Log(), chash=hashlib.sha256(CI_CONTRACT).hexdigest())
    submitted(log, cid(3))
    for n, payload in enumerate(list(logged) + ([gate_record(**record_changes)] if gate else [])):
        log.add('record.added', payload, 'held-%d' % n)
    seen = []

    def derive_inputs(given):
        seen.append(given.get('status'))
        return governor.derive_inputs(given)

    # the stand-in governor: only what evaluate_task takes from gov
    gov = types.SimpleNamespace(derive_inputs=derive_inputs, evaluate=governor.evaluate,
                                _record_id=stand_id or governor._record_id)
    more = dict({'levels': {}} if levels else {}, status=copy.copy(status))
    out = run(log, contract_bytes=CI_CONTRACT, values=values(**more), extra_records=list(extra),
              gov=gov, ci_read_in_run=ids)[0]
    decisions = [a[2] for a in log.appends if a[1].startswith('decision.')]
    LAST['log'] = log.log
    return out, seen, (decisions[-1] if decisions else None)


LAST = {}


def replayed(change):
    """The findings of the replay of the decision of the last call, its payload changed by change first; the preparation
    of the replay (Git, sources, inputs) is stood in."""
    lines = LAST['log'].splitlines(keepends=True)
    event = records.check_log(LAST['log']).lines[-1].event
    payload = dict(event['payload'])
    change(payload)
    prepared = {'git': Repo(chain()), 'event': event, 'task_id': TASK, 'payload': payload,
                'cut_log': b''.join(lines[:-1]), 'contract_bytes': CI_CONTRACT, 'declared': DECLARED,
                'values': values(levels={}, status={'P-CRED': 'PASS'})}
    with mock.patch.object(decision_replay, '_prepare_acceptance', lambda *a, **k: prepared):
        return decision_replay._replay_acceptance(REPO, LAST['log'], len(lines) - 1, 'pin', cid(3), None)


class TheLoggedDecision(unittest.TestCase):
    def test_the_log_with_the_key_is_in_form_and_the_replay_takes_the_ids_from_it(self):
        answer = fetched()
        judged([answer], [answer['record_id']])
        self.assertEqual(records.check_log(LAST['log']).findings(), [])
        with mock.patch.object(governor, 'derive_inputs', wraps=governor.derive_inputs) as spy:
            self.assertEqual(replayed(lambda payload: None), [])
        self.assertEqual([c.args[0].get('status') for c in spy.call_args_list], [{'P-CRED': 'PASS'}, STATUS])

    def test_the_replay_of_a_decision_with_the_key_removed_names_the_key(self):
        answer = fetched()
        judged([answer], [answer['record_id']])
        self.assertEqual(replayed(lambda payload: payload.pop('ci_read_in_run')),
                         ['record: the recomputed record differs from the logged one at: ci_read_in_run, '
                          'record_id'])

    def test_the_replay_of_a_decision_whose_list_alone_was_changed_names_the_record_id(self):
        answer = fetched()
        judged([answer], [answer['record_id']])
        self.assertEqual(replayed(lambda payload: payload.update(ci_read_in_run=[answer['record_id'], 'x'])),
                         ['record: the recomputed record differs from the logged one at: record_id'])

    def test_a_key_that_is_not_a_list_of_texts_is_out_of_form(self):
        answer = fetched()
        payload = judged([answer], [answer['record_id']])[2]
        self.assertEqual(records.check_decision('decision.acceptance', payload), [])
        for bad in ('x', [''], [1], None):
            found = records.check_decision('decision.acceptance', dict(payload, ci_read_in_run=bad))
            self.assertIn('ci_read_in_run', ' '.join(str(f) for f in found), bad)


class TheSecondDerivation(unittest.TestCase):
    def test_an_answer_this_run_read_gives_the_status_and_the_decision_names_it(self):
        answer = fetched()
        out, seen, decision = judged([answer], [answer['record_id']])
        self.assertEqual(out['result'], 'evaluated', out['findings'])
        self.assertEqual(seen, [{'P-CRED': 'PASS'}, STATUS])
        self.assertEqual(decision['ci_read_in_run'], [answer['record_id']])

    def test_the_status_the_caller_gave_is_removed_and_nothing_else_gives_it(self):
        answer = fetched()
        for ids, named in ((None, []), ([], []), (['no-such-record'], ['no-such-record'])):
            out, seen, decision = judged([answer], ids)
            self.assertEqual(out['result'], 'evaluated', out['findings'])
            self.assertEqual(seen, [{'P-CRED': 'PASS'}], (ids, out['findings']))
            self.assertEqual(decision.get('ci_read_in_run'), named)

    def test_only_the_named_answers_are_the_facts(self):
        """A logged answer that this run did not read does not carry the record; neither does a named refused answer."""
        other, mine, refused = fetched(), fetched(head=cid(2)), fetched(result='refused')
        another = fetched(run_id=48)
        # the third: a read answer of another run is named while the unnamed one would carry the record
        for logged, ids in (([other, mine], [mine['record_id']]), ([other, refused], [refused['record_id']]),
                            ([other, another], [another['record_id']]),
                            ([other], [other['record_id'], 'no-such-record'])):  # one good id beside an unknown one
            out, seen, _ = judged(logged, ids)
            self.assertEqual((out['result'], seen), ('evaluated', [{'P-CRED': 'PASS'}]), (ids, out['findings']))

    def test_a_blocking_record_or_one_the_check_lowers_gives_no_status(self):
        answer = fetched()
        for changes in ({'outcome': 'blocking', 'blocking_kind': 'other'}, {'ci_run': {'run_id': '47', 'job_id': '92', 'step': '3'}},
                        {'commit': cid(2)}):
            out, seen, _ = judged([answer], [answer['record_id']], **changes)
            self.assertEqual((out['result'], seen), ('evaluated', [{'P-CRED': 'PASS'}]), (changes, out['findings']))

    def test_no_external_record_of_the_log_gives_no_status(self):
        """An id of another kind of record; a CI record given only through extra_records; no external CI record."""
        answer = fetched()
        for ids, more in ((['r-gate'], {}), ([answer['record_id']], {'gate': False, 'extra': [gate_record()]}),
                          ([answer['record_id']], {'gate': False})):
            out, seen, _ = judged([answer], ids, **more)
            self.assertEqual((out['result'], seen), ('evaluated', [{'P-CRED': 'PASS'}]), (more, out['findings']))

    def test_one_lowered_record_among_two_gives_no_status(self):
        """The mixed case of D-11804 (2) and (4): the code asks this of all the records, so one that keeps its class is
        not enough."""
        answer = fetched()
        for job, wanted in (('91', STATUS), ('92', {'P-CRED': 'PASS'})):
            other = gate_record('r-other', ci_run={'run_id': '47', 'job_id': job, 'step': '3'})
            out, seen, _ = judged([answer, other], [answer['record_id']])
            self.assertEqual((out['result'], seen[-1]), ('evaluated', wanted), (job, out['findings']))

    def test_a_status_that_is_no_dict_gives_no_p_cred_in_the_second_derivation(self):
        answer = fetched()
        _, seen, _ = judged([answer], [answer['record_id']], status=[('P-CRED', 'PASS')])
        self.assertEqual(seen[-1], {'CI_CLASS_VERIFIED': 'PASS'})

    def test_the_record_id_is_made_by_the_governor_given(self):
        answer = fetched()
        decision = judged([answer], [answer['record_id']], stand_id=lambda record: 'decision-' + 'e' * 64)[2]
        self.assertEqual(decision['record_id'], 'decision-' + 'e' * 64)

    def test_a_named_answer_whose_id_is_not_the_digest_of_its_value_gives_no_status(self):
        answer = fetched()
        forged = dict(answer, record_id=answer['record_id'].rsplit('-', 1)[0] + '-' + '0' * 64)
        self.assertEqual(judged([answer, forged], [answer['record_id'], forged['record_id']])[1], [{'P-CRED': 'PASS'}])

    def test_the_record_id_of_the_decision_covers_the_named_answers(self):
        answer = fetched()
        with_it, without = (judged([answer], ids)[2] for ids in ([answer['record_id']], ['no-such-record']))
        self.assertEqual(with_it['record_id'], governor._record_id(with_it))
        self.assertNotEqual(with_it['record_id'], without['record_id'])

    def test_without_levels_nothing_changes(self):
        answer = fetched()
        out, seen, decision = judged([answer], [answer['record_id']], levels=False)
        self.assertEqual(seen, [STATUS])
        self.assertNotIn('ci_read_in_run', decision)

    def test_ids_of_another_shape_refuse(self):
        for ids in ('x', ('x',), [1], ['']):
            out = run(ci_read_in_run=ids)[0]
            self.assertEqual((out['result'], out['reason']), ('refused', 'argument'), ids)


class TheCommand(unittest.TestCase):
    def test_with_levels_a_covered_run_is_read_again_and_its_id_reaches_evaluate_task(self):
        answer = fetched()
        payload, given = gate_record(), []
        made = {'refusal': None, 'evidence': {'uncovered': [], 'ci': {}}, 'ci_records': [], 'declared': DECLARED,
                'values': {'levels': {}}}
        made['evidence']['already_in_log'] = [payload['record_id']]

        def evaluate_task(*args, **kw):
            given.append(kw.get('ci_read_in_run'))
            return dict(dict.fromkeys(evaluation.RESULT_KEYS), result='evaluated', findings=[])

        events = ('h', None, None, cid(3), None, [payload, answer])
        loaded = {'result': 'present', 'provenance': {}, 'changed_paths': [], 'sources': {}}
        stand = {(evaluation, '_task_events'): events, (evaluate_command, '_contract'): ({}, 's', b'c'),
                 (evaluate_command, '_ci'): ([], {}), (evaluate_command, '_policy_ref'): cid(1),
                 (evaluate_command.evaluation_sources, 'load_sources'): loaded,
                 (evaluate_command, '_same_contract'): True, (evaluate_command, '_tree'): {},
                 (evaluate_command.eval_inputs, 'eval_inputs'): made,
                 (evaluate_command.evaluation_intake, 'manifest'):
                     {'result': 'present', 'sha256': 'm', 'text': 't', 'record': {}},
                 (evaluate_command, '_records_to_append'): [], (evaluate_command, '_append_all'): None}
        patches = [mock.patch.object(owner, name, lambda *a, value=value, **k: value)
                   for (owner, name), value in stand.items()]
        patches.append(mock.patch.object(evaluation, 'evaluate_task', evaluate_task))
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)
        out = evaluate_command.evaluate(FS_ROOT, REPO, TASK, '', REC, NOW, read=Repo(chain()),
                                        read_log=lambda root: b'', fetch=lambda run_id: answered())
        self.assertEqual((out['result'], given), ('evaluated', [[answer['record_id']]]), out['findings'])


class TheRefetch(unittest.TestCase):
    def test_with_the_list_a_covered_run_is_read_again_and_the_read_ids_are_collected(self):
        ci = [record('r-%d' % n, ci_run={'run_id': '47', 'job_id': '91', 'step': str(n)}) for n in (3, 4)]
        read_answer = copy.deepcopy(ANSWER)
        read_answer['jobs'][0]['steps'].append({'number': 4, 'name': 'G1 more', 'conclusion': 'success'})
        value = ci_read.fetch_value(47, copy.deepcopy(read_answer))
        held = dict(fetched(), record_id=ci_read.fetch_record_id(value), ci_fetch=value)
        for answer, wanted in ((read_answer, [held['record_id']]), (REFUSED, [])):
            calls, ids = [], []

            def fetch(run_id, answer=answer):
                calls.append(run_id)
                return copy.deepcopy(answer)

            evaluate_command._refetch(TASK, ci, [held], REC, fetch, ids)
            self.assertEqual((calls, ids), ([47], wanted))
        calls = []
        self.assertEqual(evaluate_command._refetch(TASK, ci, [held], REC, calls.append), ([], []))
        self.assertEqual(calls, [])


if __name__ == '__main__':
    unittest.main()
