"""The producer of reconcile's values (task TASK-283; DEF-0030 and DEF-0058: the inputs of the
stale-evidence trigger).

values_at(repo, commit, log, read=None, max_tasks=1000) returns a mapping with exactly the keys
result, values, uncovered and findings. On "present", values is {"articles": <list>, "tasks":
{<task id>: <facts>}} in the form that reconcile.reconcile takes for its argument values, findings
is [] and uncovered is a sorted list, without duplicates, of {ref, detail}: what the function could
not give. On "refused", values is None, uncovered is [] and findings is a non-empty list of strs;
the answer is never partial. The function never raises.

The tasks are the DONE tasks of the log: the task ids of its task.done events, after
records.check_log finds nothing. A task id that is not TASK- and three digits, the form stale.stale
takes, is left out with one uncovered entry, since stale.stale does not take it.
The contract of each other task is read at commit by base_inputs.contract_at, and its
facts are:
- read_set: one entry per path of read_set.paths ({entry, kind "path", patterns [path]}), one per
  interface ({entry, kind "interface", patterns the path of its component by
  base_inputs.components_of}) and one per schema ({entry, kind "schema", patterns None}). When
  components_of refuses (read_set.schemas not empty, which the self-build does not support, or an
  interface out of its form or listed twice), every interface entry has patterns None.
- read_set_estimate: always True, because the observed read-set is null by rule
  (resume_log_inputs).
- intent_current: for each entity of input_state.intent_versions, in sorted order, a version v<N>. For
  an id (REQ, SPEC or ADR; intent_files) it is the version in the front matter of the file the id names
  at commit; for a path, the version that intent_map.map_intent_versions gives for the SHA-256 of the
  UTF-8 bytes of the file at commit, one entity per call. The file is read by base_files.read_file
  only; an absent file is its refusal.
A task whose contract is refused, or whose read_set or input_state is out of form, is left out of
values with one uncovered entry, and its entities' entries are not given. An entity whose file
cannot be read, a path whose hash no decision-matrix row names, or an id whose file a rule of
specification 2 section 10a refuses (a specification that names a requirement which cannot be read or is
refused included), is left out of intent_current with one uncovered entry.
When the decision matrix cannot be read, one entry with ref "intent_current" is
given and every task's intent_current is {}. Nothing is guessed.

The articles come from docs/specs/evaluation-policy-gov-aieos.md at commit, read by
evaluation_policy; a policy that is missing, refused or a gap refuses the whole call, because an
empty list would make the drift check silent.

A project with a constitution of its own (task TASK-385; DEF-0271; project_constitution): the articles are
that file's, an article without a scope standing for every path, and the evaluation policy is not read; an
empty list there is the project's own statement that it has none. One that is refused refuses the call.
Such a project needs no decision matrix: where it has none, every path among the intent_versions is
left out with one uncovered entry: "no_row" or, when its own file gives no hash, why, such as "<path> is
missing"; an id is read as above. A file at the root named docs, in
the place of the folder, is not taken as having none: the matrix then counts as one that cannot be read.
A name in a scope of that file with more than three "*" is given to the drift check as "*" (_bounded), because
the matching there tries the places of the stars one after the other and could keep a start from ending. "*"
meets every name that the longer form meets, so the article applies to more paths, never to fewer: it can be
listed as uncovered although its scope meets no changed path, and in main_run a failed rule of it can be
recorded for a change outside its scope. A name with three "*" or fewer goes as it is written; its steps still
grow with the length of a changed name.

What it does not do: it gives no rule results (the caller passes rule_results, as run_trigger does for main_run,
and with none every applicable article is uncovered "no rule result"); it calls no reconcile and
appends nothing; it reads through read only, writes nothing, opens no file, reads no clock and no
environment, and starts no process but through read.

Limits: a project without a constitution.yaml has the self-build's policy path only; the contract is read at commit,
not at the accepted commit; the limits L1 to L3 of intent_map are inherited.
"""
import hashlib
import re

from aieos_bootstrap import base_files, base_inputs, evaluation_policy, gitread, intent_files, intent_map
from aieos_bootstrap import project_constitution, project_rules, records, scope_reconcile

POLICY_PATH = 'docs/specs/evaluation-policy-gov-aieos.md'
MATRIX_PATH = 'docs/pre-genesis/decision-matrix.md'
MAX_ENTITIES = 100
MAX_STARS = 3  # in one name of a scope of a project's own constitution

_COMMIT = re.compile(r'[0-9a-f]{40}|[0-9a-f]{64}')
_TASK = re.compile(r'TASK-[0-9]{3}')


class _Stop(Exception):
    """A refusal: its findings."""

    def __init__(self, findings):
        Exception.__init__(self, findings[0])
        self.findings = list(findings)


def _memo(read):
    """read wrapped by a memo keyed by its arguments."""
    seen = {}

    def run(repo, args, timeout=30):
        key = (repo, tuple(args), timeout)
        if key not in seen:
            seen[key] = read(repo, args, timeout)
        return seen[key]
    return run


def _arguments(repo, commit, log, read, max_tasks):
    found = []
    if type(repo) is not str or repo == '':
        found.append('argument: repo is not a non-empty str')
    if type(commit) is not str or _COMMIT.fullmatch(commit) is None:
        found.append('argument: commit is not 40 or 64 lowercase hexadecimal characters')
    if type(log) is not bytes:
        found.append('argument: log is not bytes')
    if read is not None and not callable(read):
        found.append('argument: read is not callable')
    if type(max_tasks) is not int or not 1 <= max_tasks <= 10000:
        found.append('argument: max_tasks is not an int from 1 to 10000')
    if found:
        raise _Stop(found)


def _done_ids(log, max_tasks):
    report = records.check_log(log)
    found = ['log: line %d: %s' % (n, f) for n, f in report.findings()]
    if found:
        raise _Stop(found)
    events = [line.event for line in report.lines if line.duplicate_of is None]
    ids = sorted({e['task_id'] for e in events if e['type'] == 'task.done'})
    if len(ids) > max_tasks:
        raise _Stop(['log: %d DONE tasks, more than max_tasks %d' % (len(ids), max_tasks)])
    return ids


def _bounded(pattern):
    """A pattern with "*" in the place of each name that holds more than MAX_STARS of them; see the module docstring."""
    return '/'.join('*' if name.count('*') > MAX_STARS else name for name in pattern.split('/'))


def _own_articles(repo, commit, read):
    """The articles of a project's own constitution in the drift check's form, one without a scope for every path; None
    where the project has no such file (task TASK-385)."""
    own = project_constitution.read(repo, commit, read)
    if own['result'] == 'refused':
        raise _Stop(['articles: ' + f for f in own['findings']])
    if own['result'] == 'absent':
        return None
    return [{'id': a['id'], 'scope': ['**'] if a['scope'] is None else [_bounded(p) for p in a['scope']['paths']]}
            for a in own['articles']]


def _articles(repo, commit, read):
    got, found = base_files.read_file(repo, commit, POLICY_PATH, read)
    if project_rules.is_missing(found, POLICY_PATH):
        fixed = base_files.read_file(repo, commit, scope_reconcile.CONSTITUTION_PATH, read)
        why = project_constitution.neither(fixed[1])
        if why is not None:
            raise _Stop(['articles: ' + why])
    if found is not None:
        raise _Stop(['articles: ' + f for f in found])
    policy = evaluation_policy.read_evaluation_policy(got['text'])
    if policy['result'] != 'present':
        f = policy['findings'][0]
        raise _Stop(['articles: the policy is refused: %s at line %s: %s'
                     % (f['reason'], f['line'], f['detail'])])
    articles = policy['sources'].get('articles')
    if not isinstance(articles, list):
        raise _Stop(['articles: the policy gives no list of articles (a gap)'])
    return articles


def _matrix(repo, commit, read, uncovered, own=False):
    got, found = base_files.read_file(repo, commit, MATRIX_PATH, read)
    if own and project_rules.is_missing(found, MATRIX_PATH):
        return ''
    if found is not None:
        uncovered.add(('intent_current', 'decision matrix: %s' % found[0]))
        return None
    return got['text']


def _read_set(contract):
    """The read_set facts of a contract; a ValueError when the read_set or a list in it is out of form."""
    rs = contract.get('read_set')
    if not isinstance(rs, dict):
        raise ValueError('read_set is not a map')
    paths = rs.get('paths', [])
    schemas = rs.get('schemas', [])
    if not (isinstance(paths, list) and all(isinstance(p, str) and p != '' for p in paths)):
        raise ValueError('read_set.paths is not a list of strs')
    if not (isinstance(schemas, list) and all(isinstance(s, str) and s != '' for s in schemas)):
        raise ValueError('read_set.schemas is not a list of strs')
    entries = [{'entry': p, 'kind': 'path', 'patterns': [p]} for p in paths]
    parts, found = base_inputs.components_of(contract)
    where = {}
    if found is None:
        components, interfaces = parts
        by_id = {c['id']: c['paths'] for c in components}
        where = {i['id']: list(by_id[i['component']]) for i in interfaces}
    ifaces = rs.get('interfaces', [])
    if not (isinstance(ifaces, list) and all(isinstance(i, str) and i != '' for i in ifaces)):
        raise ValueError('read_set.interfaces is not a list of strs')
    entries += [{'entry': i, 'kind': 'interface', 'patterns': where.get(i)} for i in ifaces]
    entries += [{'entry': s, 'kind': 'schema', 'patterns': None} for s in schemas]
    return entries


def _hash_at(repo, commit, path, read):
    got, found = base_files.read_file(repo, commit, path, read)
    if found is not None:
        return None, found[0]
    return hashlib.sha256(got['text'].encode('utf-8')).hexdigest(), None


def _text(repo, commit, path, read):
    """(text, None), or (None, why), of the file at commit, the form intent_files.version_of reads through."""
    got, found = base_files.read_file(repo, commit, path, read)
    return (got['text'], None) if found is None else (None, found[0])


def _version_at(repo, commit, ident, read):
    """The version in the file an id names at commit: (version, None), or (None, why)."""
    text, why = _text(repo, commit, intent_files.path_of(ident), read)
    if why is not None:
        return None, why
    return intent_files.version_of(ident, text, lambda p: _text(repo, commit, p, read))


def _intents(repo, commit, contract, matrix, read, task_id, uncovered):
    """The intent_current facts of a contract; a ValueError when input_state or intent_versions is out of form."""
    state = contract.get('input_state')
    if state is None:
        return {}
    if not isinstance(state, dict):
        raise ValueError('input_state is not a map')
    versions = state.get('intent_versions')
    if versions is None:
        return {}
    if not isinstance(versions, dict) or len(versions) > MAX_ENTITIES:
        raise ValueError('input_state.intent_versions is not a map of at most %d entities' % MAX_ENTITIES)
    if matrix is None:
        return {}
    current = {}
    for path in sorted(versions, key=str):
        if intent_files.kind_of(path) is not None:
            version, why = _version_at(repo, commit, path, read)
            if version is None:
                uncovered.add((task_id, 'intent_current, %s: %s' % (path, why)))
                continue
            current[path] = version
            continue
        digest, why = _hash_at(repo, commit, path, read)
        if digest is None:
            uncovered.add((task_id, 'intent_current, %s: %s' % (path, why)))
            continue
        mapped = intent_map.map_intent_versions({path: digest}, matrix)
        if mapped['value'] is None:
            uncovered.add((task_id, 'intent_current, %s: %s' % (path, mapped['findings'][0]['reason'])))
            continue
        current[path] = mapped['value'][path]
    return current


def _facts(repo, commit, task_id, matrix, read, uncovered):
    """The facts of one DONE task, or None with one uncovered entry."""
    got, found = base_inputs.contract_at(repo, commit, task_id, read)
    if found is not None:
        uncovered.add((task_id, 'contract_at: %s' % found[0]))
        return None
    contract = got[0]
    local = set()
    try:
        read_set = _read_set(contract)
        current = _intents(repo, commit, contract, matrix, read, task_id, local)
    except ValueError as e:
        uncovered.add((task_id, 'contract: %s' % e))
        return None
    uncovered.update(local)
    return {'intent_current': current, 'read_set': read_set, 'read_set_estimate': True}


def _build(repo, commit, log, read, max_tasks):
    _arguments(repo, commit, log, read, max_tasks)
    memo = _memo(gitread.run if read is None else read)
    ids = _done_ids(log, max_tasks)
    own = _own_articles(repo, commit, memo)
    articles = _articles(repo, commit, memo) if own is None else own
    uncovered = set()
    matrix = _matrix(repo, commit, memo, uncovered, own is not None)
    tasks = {}
    for task_id in ids:
        if _TASK.fullmatch(task_id) is None:
            uncovered.add((task_id, 'task id: not TASK- and three digits, the form stale.stale takes'))
            continue
        facts = _facts(repo, commit, task_id, matrix, memo, uncovered)
        if facts is not None:
            tasks[task_id] = facts
    return {'articles': articles, 'tasks': tasks}, sorted(uncovered)


def values_at(repo, commit, log, read=None, max_tasks=1000):
    """The values argument of reconcile.reconcile at commit, with what could not be given, or a refusal."""
    try:
        values, uncovered = _build(repo, commit, log, read, max_tasks)
        return {'result': 'present', 'values': values, 'findings': [],
                'uncovered': [{'ref': r, 'detail': d} for r, d in uncovered]}
    except _Stop as s:
        return {'result': 'refused', 'values': None, 'findings': s.findings, 'uncovered': []}
    except Exception as e:
        found = ['values_at: an unexpected %s' % type(e).__name__]
        return {'result': 'refused', 'values': None, 'findings': found, 'uncovered': []}
