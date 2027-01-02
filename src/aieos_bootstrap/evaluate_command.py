"""The steps of the command ``aieos evaluate`` (task TASK-162; BT3b-2d-2b of DEF-0136 and DEF-0152; specification 7
revision 14, section 3; decisions D-7276 to D-7298). One submitted task is evaluated from the project's event log, its
contract at the evaluated commit, the saved CI data given as one JSON text and the evaluation sources at the contract's
base commit; and, when its text is given, a reviews file (task TASK-166; DEF-0159 part B).

``evaluate(root, repo, task_id, ci_text, recorder, now, read=None, read_log=None, append=None,
reviews_text=None, fetch=None)`` returns a mapping with
exactly the keys result, reason, findings, event_id, decision, next_task_state, manifest_sha256, manifest, appended and
uncovered. result is "evaluated", "duplicate" or "refused". reason is None unless refused, and then one of argument,
log, state, contract, ci, policy_ref, sources, inputs, reviews, manifest, append and evaluate. findings is a list of str: a
refusal of a called module is given as "<its reason>: <its detail>" or as its own finding texts; the first refusal ends
the call. appended is the list of the record ids whose appends the writer confirmed, in order.
uncovered is the uncovered list of eval_inputs' evidence, or None before that step succeeded. manifest_sha256 and
manifest are the manifest's SHA-256 and text once the manifest step succeeded, and None before. No Exception
leaves the function (an unexpected one is a refusal
with the reason of the step it happened in, naming its type); a BaseException that is not an Exception passes through.
read_log (default writer.read_log) and append (default writer.append_event) are looked up at each call; read is passed
to every Git reader.

The steps, in order. The arguments: root and repo non-empty absolute paths, task_id TASK- and digits, ci_text a str,
recorder a non-empty str, now a timezone-aware UTC datetime with whole seconds, reviews_text None or a str; nothing is read or written before they
pass. (1) The log is read once; the approved contract_hash, the evaluated commit and the task's record payloads come from
evaluation._task_events over those bytes (a private helper, used as evaluation_sources uses evaluation._task_commits).
(2) The contract is read at that commit by base_inputs.contract_at, and the bytes given to the evaluation are read at the
same commit through base_files.read_file at the places of contract_path.candidates; their SHA-256 must be the one
contract_at gave and the approved contract_hash. (3) The CI data is parsed by evaluation_sources.parse_json and read by
evaluation_intake.read_ci_data. (4) policy_ref is the contract's input_state.base_commit, 40 lowercase hexadecimal
characters other than the evaluated commit, and evaluation_sources.load_sources is given the logs of the runs of step 3
and no other. The loader's provenance must then hold exactly one mapping with the key contract, whose keys are
contract and commit and whose values are the SHA-256 of step 2 and the evaluated commit; anything else refuses with
reason sources and nothing is appended (task TASK-163; D-7351). With the real loader it holds by construction.
(5) eval_inputs.eval_inputs assembles the inputs. Only with a reviews_text, governor.derive_inputs then derives
the evidence profile from a copy of the inputs' values, and evaluation_intake.read_reviews makes the review records
from the text, bound to the evaluated commit, the inputs' declared intent versions and the recorder; a refusal of
the maker, or a profile that cannot be derived, refuses with reason reviews and nothing is appended.
(6) evaluation_intake.manifest makes the manifest from fresh copies of what it is given and, with a reviews_text,
names the text's SHA-256. Between steps 6 and 7 the CI runs that the CI records of the evaluation (eval_inputs'
records and those it found in the log already) name in their ci_run are read again from the CI service (task TASK-200;
DEF-0051; specification 7 section 3, revision 17), each run id once, through fetch (default ci_read.read_run, looked up
at each call), unless the log's well-formed "read" ci_fetch answers of the task for that run already hold every job id
and step number named, each with a non-null conclusion; where the policy holds levels, every named run is read again whatever the log holds,
and the record ids of the "read" answers go to evaluate_task as ci_read_in_run (task TASK-366). The manifest and review conflicts refuse before any request. A run
that cannot be read (a refused answer, a reader that raises) is a finding, never a refusal. Each
answer, read or refused, becomes a ci_fetch record that is appended in step 7 first, unless the log holds its record_id.
No standing is computed from these records here (a later task, TASK-201, applies the check). (7) The records to append
are the ci_fetch records, then eval_inputs' CI records, then the review records and then
the manifest record; a review record or the manifest record is left out when the log holds an equal payload under
its record_id (a different one is a refusal with nothing written);
the event id of a record is the SHA-256 of "evaluation-record", the task id and the record id joined by line feeds. Each
is first decided with eventlog.append over the log and the lines decided so far; only then is each written through append
with expected_log_sha256, the SHA-256 of the log read followed by the lines this call has appended. An exception of
append refuses with a finding that names the record and says that whether it was written is not known: the writer can
raise after the line is on disk, and the log is read once. (8)
evaluation.evaluate_task evaluates and appends the decision; it reads the log again and its append is not guarded.

The module opens no file, starts no process and reads no clock and no environment; the only network read is the one
that fetch makes (the default, ci_read.read_run, makes at most two anonymous requests per run to one fixed host; each
real run of the command that can make a request is a use of an external service, its own decision, decision-matrix row
A73). It writes only through append and through evaluate_task's append.

Limits: nothing checks that the base commit is one that the owner or the decision agent trusts; the guard covers only the
appends of step 7, so with no record left to append step 7 calls nothing and a root without a store is not refused
there; a refusal in step 7 or 8 may leave records with no decision; the CI texts are the caller's fetch,
trusted unedited; the sources are those of gov-AIEOS or, where a project states rules of its own, that project's (task
TASK-402), where the governor.py, the CI and the GitHub repository of gov-AIEOS are still looked for, and its decision
matrix where a contract names a path in its intent_versions, so a project without that governor.py is refused;
with the sources' open gaps a task is refused at step 5.
Limits of the reviews: they are the caller's statement, and nothing checks that a review happened, who wrote the
file, the models or the decision reference; no record of the class human_authority is made, so a task whose
owner-kept act is set cannot have its human types met here; a review binds the commit and the intent versions, so
a later commit needs new reviews; the record_id does not hold the intent versions, so a changed version at the
same commit refuses with append; a failed review stays in the log and the governor counts it, so at that commit no
later pass clears it; whoever writes the log is trusted.
"""
import datetime
import hashlib
import os
import re

from aieos_bootstrap import base_files
from aieos_bootstrap import base_inputs
from aieos_bootstrap import ci_read
from aieos_bootstrap import contract_path
from aieos_bootstrap import eval_inputs
from aieos_bootstrap import evaluation
from aieos_bootstrap import evaluation_intake
from aieos_bootstrap import evaluation_sources
from aieos_bootstrap import eventlog
from aieos_bootstrap import governor
from aieos_bootstrap import records
from aieos_bootstrap import writer

RESULT_KEYS = ('result', 'reason', 'findings', 'event_id', 'decision', 'next_task_state', 'manifest_sha256',
               'manifest', 'appended', 'uncovered')
EVENT_ID_PREFIX = 'evaluation-record'
_RECORD_EVENT = 'record.added'
_OTHER_CONTRACT = "sources: the loader's contract digest or commit differs from the command's"
_TASK = re.compile(r'TASK-[0-9]+')
_COMMIT = re.compile(r'[0-9a-f]{40}')
_RUN_ID = re.compile(r'[1-9][0-9]{0,18}')
_ZERO = datetime.timedelta(0)


class _Refuse(Exception):
    """A refusal of a step: its reason and its findings."""

    def __init__(self, reason, findings):
        Exception.__init__(self, reason)
        self.reason = reason
        self.findings = list(findings)


def _texts(findings):
    """The findings of a called module as texts: a str as it is, a mapping as "<reason>: <detail>"."""
    return [f if isinstance(f, str) else '%s: %s' % (f['reason'], f['detail']) for f in findings]


def _argument_findings(root, repo, task_id, ci_text, recorder, now):
    found = []
    for name, value in (('root', root), ('repo', repo)):
        if not (isinstance(value, str) and value and os.path.isabs(value)):
            found.append('argument: %s is not a non-empty absolute path string' % name)
    if not (isinstance(task_id, str) and _TASK.fullmatch(task_id)):
        found.append('argument: task_id is not TASK- followed by digits')
    if not isinstance(ci_text, str):
        found.append('argument: ci_text is not a str')
    if not (isinstance(recorder, str) and recorder):
        found.append('argument: recorder is not a non-empty string')
    if not (isinstance(now, datetime.datetime) and now.tzinfo is not None and now.utcoffset() == _ZERO
            and now.microsecond == 0):
        found.append('argument: now is not a timezone-aware datetime in UTC with whole seconds')
    return found


def _tree(value):
    """A copy of plain data in which every dict and list is new at every place it stands."""
    if isinstance(value, dict):
        return {k: _tree(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_tree(v) for v in value]
    return value


def _contract(repo, commit, task_id, approved_hash, read):
    """Step 2: (the contract, its SHA-256, its bytes)."""
    answer, found = base_inputs.contract_at(repo, commit, task_id, read)
    if answer is None:
        raise _Refuse('contract', _texts(found))
    contract, sha = answer
    data = None
    for place in contract_path.candidates(task_id):
        value, _ = base_files.read_file(repo, commit, '/'.join(place), read)
        if value is None:
            continue
        candidate = value['text'].encode('utf-8')
        if hashlib.sha256(candidate).hexdigest() == sha:
            data = candidate
            break
    if data is None:
        raise _Refuse('contract', ['contract: no file read at the evaluated commit has the SHA-256 contract_at gave'])
    if sha != approved_hash:
        raise _Refuse('contract', ['contract: its SHA-256 is not the approved contract_hash'])
    return contract, sha, data


def _ci(ci_text, task_id, commit):
    """Step 3: (the eligible runs, the file hashes)."""
    parsed = evaluation_sources.parse_json(ci_text)
    if parsed['findings']:
        raise _Refuse('ci', _texts(parsed['findings']))
    if not isinstance(parsed['value'], dict):
        raise _Refuse('ci', ['ci: the CI data is not a JSON object'])
    intake = evaluation_intake.read_ci_data(parsed['value'], task_id, commit)
    if intake['result'] != 'present':
        raise _Refuse('ci', _texts(intake['findings']))
    return intake['runs'], intake['files']


def _policy_ref(contract, commit):
    state = contract.get('input_state')
    ref = state.get('base_commit') if isinstance(state, dict) else None
    if not (isinstance(ref, str) and _COMMIT.fullmatch(ref)):
        raise _Refuse('policy_ref', ['policy_ref: the contract names no input_state.base_commit of 40 lowercase '
                                     'hexadecimal characters'])
    if ref == commit:
        raise _Refuse('policy_ref', ['policy_ref: the base commit of the contract is the evaluated commit'])
    return ref


def _same_contract(provenance, sha, commit):
    """Whether the loader's provenance, a list of mappings, holds exactly one mapping with the key contract, and that
    one is the contract the command read: sha at commit (task TASK-163; D-7351)."""
    if type(provenance) is not list or not all(type(entry) is dict for entry in provenance):
        return False
    found = [entry for entry in provenance if 'contract' in entry]
    return len(found) == 1 and found[0] == {'contract': sha, 'commit': commit}


def _records_to_append(ci_records, manifest_record, payloads):
    """The CI records, then the manifest record unless the log holds it already; a conflicting one refuses."""
    held = [p for p in payloads if p.get('record_id') == manifest_record['record_id']]
    if held and not all(p == manifest_record for p in held):
        raise _Refuse('append', ['append: the log holds another record under the manifest record_id %s'
                                 % manifest_record['record_id']])
    return list(ci_records) + ([] if held else [manifest_record])


def _reviews(text, task_id, commit, made, recorder):
    """The review step: read_reviews' answer for the profile the governor derives from the inputs, or the refusal."""
    try:
        derived = governor.derive_inputs(_tree(made['values']))
    except ValueError:
        derived = None
    if derived is None or derived['evidence_profile'] is None:
        raise _Refuse('reviews', ['reviews: the evidence profile cannot be derived'])
    given = evaluation_intake.read_reviews(text, task_id, commit, derived['evidence_profile'],
                                           _tree(made['declared']['intent_versions']), recorder)
    if given['result'] != 'present':
        raise _Refuse('reviews', _texts(given['findings']))
    return given


def _fresh(review_records, payloads):
    """The review records the log does not hold already; a conflicting one refuses."""
    fresh = []
    for record in review_records:
        held = [p for p in payloads if p.get('record_id') == record['record_id']]
        if held and not all(p == record for p in held):
            raise _Refuse('append', ['append: the log holds another record under the record_id %s'
                                     % record['record_id']])
        if not held:
            fresh.append(record)
    return fresh


def _event_id(task_id, record_id):
    return hashlib.sha256('\n'.join((EVENT_ID_PREFIX, task_id, record_id)).encode('utf-8')).hexdigest()


def _named_steps(ci_records):
    """{run_id: {(job_id, step)}} of the ci_run of each record that carries one."""
    out = {}
    for record in ci_records:
        run = record.get('ci_run')
        if isinstance(run, dict):
            out.setdefault(str(run.get('run_id')), set()).add((run.get('job_id'), run.get('step')))
    return out


def _held_steps(run_id, task_id, payloads):
    """{(job_id, step)} with a non-null conclusion in the log's well-formed read answers of the task for the run."""
    held = set()
    for record in payloads:
        if 'ci_fetch' not in record or record.get('subject') != task_id or records.check_record(record):
            continue
        value = record['ci_fetch']
        if (value['run_id'] != run_id or value['result'] != 'read'
                or ci_read.fetch_record_id(value) != record['record_id']):
            continue
        for job in value['jobs']:
            held.update((str(job['id']), str(step['number'])) for step in job['steps'] if step['conclusion'] is not None)
    return held


def _refetch(task_id, ci_records, payloads, recorder, fetch, read_ids=None):
    """The re-fetch between steps 6 and 7: (the ci_fetch records to append, the findings). A list given as read_ids makes
    every named run be read and receives the record id of each "read" answer."""
    appending, notes = [], []
    named = _named_steps(ci_records)
    for run_id in sorted(named, key=lambda r: (len(r), r)):
        if not _RUN_ID.fullmatch(run_id) or not int(run_id) < 2 ** 63:
            notes.append('ci_fetch: the run id %r is out of form; the run is not read' % run_id)
            continue
        if read_ids is None and named[run_id] <= _held_steps(run_id, task_id, payloads):
            continue
        try:
            value = ci_read.fetch_value(int(run_id), fetch(int(run_id)))
        except Exception as exc:
            notes.append('ci_fetch: run %s could not be read: the reader raised %s' % (run_id, type(exc).__name__))
            continue
        record = {'record_id': ci_read.fetch_record_id(value), 'fact_kind': 'observation',
                  'source_class': 'deterministic_tool_local', 'recorder': recorder, 'subject': task_id,
                  'evidence_type': 'ci_fetch', 'ci_fetch': value}
        if value['result'] != 'read':
            notes.append('ci_fetch: run %s could not be read: %s' % (run_id, value['reason']))
        if records.check_record(record):
            notes.append('ci_fetch: the answer of run %s is not in the form of a record; it is not appended' % run_id)
            continue
        if read_ids is not None and value['result'] == 'read':
            read_ids.append(record['record_id'])
        if not any(p.get('record_id') == record['record_id'] for p in payloads):
            appending.append(record)
    return appending, notes


def _append_all(root, task_id, records, log, recorder, now, append, appended):
    """Step 7: check all, then append, each append guarded by the SHA-256 of the log as this call knows it."""
    events = [(record, _event_id(task_id, record['record_id'])) for record in records]
    pending = log
    for record, event_id in events:
        decided = eventlog.append(pending, _RECORD_EVENT, record, event_id, now, task_id=task_id, recorder=recorder)
        if decided.result != 'appended':
            raise _Refuse('append', ['append: record %s would not be appended (%s, %s); nothing is written'
                                     % (record['record_id'], decided.result, decided.reason)]
                          + _texts(decided.findings))
        pending = pending + decided.line
    current = log
    for record, event_id in events:
        try:
            written = append(root, _RECORD_EVENT, record, event_id, now, recorder, task_id=task_id,
                             expected_log_sha256=hashlib.sha256(current).hexdigest())
        except Exception as exc:
            raise _Refuse('append', ['append: record %s raised %s; whether it was written is not known'
                                     % (record['record_id'], type(exc).__name__)])
        if written.result != 'appended':
            raise _Refuse('append', ['append: record %s was not appended (%s, %s)'
                                     % (record['record_id'], written.result, written.reason)]
                          + _texts(written.findings))
        current = current + written.line
        appended.append(record['record_id'])


def _decide(root, repo, task_id, contract_bytes, made, recorder, now, read, read_ids=None):
    """Step 8: evaluate_task's answer, "evaluated" or "duplicate"; any other answer refuses."""
    given = (root, repo, task_id, contract_bytes, made['declared'], made['values'], [], recorder, now)
    if read_ids is None:
        answer = evaluation.evaluate_task(*given, read=read)
    else:
        answer = evaluation.evaluate_task(*given, read=read, ci_read_in_run=read_ids)
    if not (isinstance(answer, dict) and set(answer) == evaluation.RESULT_KEYS
            and answer['result'] in ('evaluated', 'duplicate', 'refused') and isinstance(answer['findings'], list)
            and all(isinstance(f, str) for f in answer['findings'])):
        raise _Refuse('evaluate', ['evaluate: evaluate_task gave an answer out of form'])
    if answer['result'] == 'refused':
        raise _Refuse('evaluate', ['evaluate: refused %s' % answer['reason']] + answer['findings'])
    return answer


def evaluate(root, repo, task_id, ci_text, recorder, now, read=None, read_log=None, append=None, reviews_text=None,
             fetch=None):
    """Evaluate one submitted task; returns a mapping with the keys RESULT_KEYS."""
    out = {'result': 'refused', 'reason': None, 'findings': [], 'event_id': None, 'decision': None,
           'next_task_state': None, 'manifest_sha256': None, 'manifest': None, 'appended': [], 'uncovered': None}
    step = 'argument'
    notes = []
    try:
        read_log = writer.read_log if read_log is None else read_log
        append = writer.append_event if append is None else append
        fetch = ci_read.read_run if fetch is None else fetch
        found = _argument_findings(root, repo, task_id, ci_text, recorder, now)
        if reviews_text is not None and not isinstance(reviews_text, str):
            found.append('argument: reviews_text is not a str')
        if not callable(fetch):
            found.append('argument: fetch is not callable')
        if found:
            raise _Refuse('argument', found)
        step = 'log'
        log = read_log(root)
        try:
            events = evaluation._task_events(lambda _root: log, root, task_id)
        except evaluation._Stop as stop:
            raise _Refuse(stop.reason, stop.findings)
        approved_hash, commit, payloads = events[0], events[3], events[5]
        step = 'contract'
        contract, sha, contract_bytes = _contract(repo, commit, task_id, approved_hash, read)
        step = 'ci'
        runs, files = _ci(ci_text, task_id, commit)
        step = 'policy_ref'
        policy_ref = _policy_ref(contract, commit)
        step = 'sources'
        loaded = evaluation_sources.load_sources(repo, policy_ref, commit, task_id, [r['log'] for r in runs], read)
        if loaded['result'] != 'present':
            raise _Refuse('sources', _texts(loaded['findings']))
        if not _same_contract(loaded.get('provenance'), sha, commit):
            raise _Refuse('sources', [_OTHER_CONTRACT])
        step = 'inputs'
        made = eval_inputs.eval_inputs(task_id, commit, policy_ref, contract, sha, loaded['changed_paths'], runs,
                                       loaded['sources'], payloads, recorder)
        if made['refusal'] is not None:
            raise _Refuse('inputs', _texts([made['refusal']]))
        out['uncovered'] = made['evidence']['uncovered']
        given = None
        if reviews_text is not None:
            step = 'reviews'
            given = _reviews(reviews_text, task_id, commit, made, recorder)
        step = 'manifest'
        manifest = evaluation_intake.manifest(task_id, commit, policy_ref, sha, _tree(loaded['provenance']),
                                              _tree(made['evidence']['ci']), _tree(files), recorder,
                                              **({} if given is None else {'reviews_sha256': given['sha256']}))
        if manifest['result'] != 'present':
            raise _Refuse('manifest', _texts(manifest['findings']))
        out['manifest_sha256'], out['manifest'] = manifest['sha256'], manifest['text']
        step = 'append'
        before = made['ci_records']
        if given is not None:
            before = list(before) + _fresh(given['records'], payloads)
        already = made['evidence'].get('already_in_log') or []
        named = list(made['ci_records']) + [p for p in payloads if p.get('record_id') in already]
        batch = _records_to_append(before, manifest['record'], payloads)  # a conflict refuses before any request
        read_ids = [] if 'levels' in made['values'] else None  # with levels every run is read again (TASK-366)
        fetched, notes = _refetch(task_id, named, payloads, recorder, fetch, read_ids)
        batch = fetched + batch
        _append_all(root, task_id, batch, log, recorder, now, append, out['appended'])
        step = 'evaluate'
        answer = _decide(root, repo, task_id, contract_bytes, made, recorder, now, read, read_ids)
        out['result'], out['findings'] = answer['result'], list(answer['findings'])
        for key in ('event_id', 'decision', 'next_task_state'):
            out[key] = answer[key]
    except _Refuse as refusal:
        out['reason'], out['findings'] = refusal.reason, refusal.findings
    except Exception as exc:
        out['result'] = 'refused'
        out['reason'], out['findings'] = step, ['%s: a step raised %s' % (step, type(exc).__name__)]
    out['findings'] = notes + list(out['findings'])
    return out
