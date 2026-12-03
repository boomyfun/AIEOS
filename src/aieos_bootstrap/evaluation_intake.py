"""The CI intake, the review records and the manifest of an evaluation (task TASK-159; BT3b-2d-1 of DEF-0136 and
DEF-0152; decisions D-7117 to D-7127; the review records task TASK-166, DEF-0159 part B): three pure functions.
read_ci_data turns the saved texts of the CI runs of a task commit, given by the caller
as a mapping from file name to text, into the run mappings that ci_evidence takes, after binding each run attempt to its
own files. manifest turns what an evaluation read into one canonical JSON text, its SHA-256 and the record.added payload
that carries them. Nothing here fetches, reads or writes a file, starts a process, reads a clock, an environment or a
network, or appends to the event log: the command does that.

read_ci_data(files, task_id, evaluated_commit) returns exactly the keys result, runs, files and findings. For each run
attempt there are three names, run-<id>-<attempt>.api.json (the answer of the GitHub API for that attempt),
run-<id>-<attempt>.view.json (gh run view --attempt <attempt> --json) and run-<id>-<attempt>.log (gh run view
--attempt <attempt> --log). The checks, in order, the first refusal ending the call: the arguments (argument); the names
(files); every text can be written as UTF-8 (plain); per attempt in numeric order, both JSON texts parse with
evaluation_sources.parse_json (json); the binding of the three files of an attempt (binding); the choice of the eligible
runs by ci_evidence.eligible_run (run); for each run with an eligible attempt, its attempts are exactly 1 to the highest
given and each is eligible (attempts); and each eligible log holds the line of the checkout step that prints the
evaluated commit (binding). result is "present" or "refused". On "present" runs holds only the eligible mappings sorted
by run id and attempt, and files holds {name, sha256} of every text given, sorted by name. On "refused" runs and files
are None and findings holds exactly one {reason, detail}. An unexpected Exception is a refusal with reason argument and a
detail that names its type.

manifest(task_id, evaluated_commit, policy_ref, contract_sha256, provenance, ci, files, recorder,
reviews_sha256=None) returns exactly the keys result, text, sha256, record and findings. With a reviews_sha256, 64
lowercase hexadecimal characters (else argument), the text also holds the key reviews_sha256; with None the answer
is the one without that parameter. The arguments are checked first (argument), then that provenance, ci and
files are plain data and that the text can be written (plain). The record has no outcome, gate, dimension or intent
versions, so it satisfies no evidence entry.

read_reviews(text, task_id, evaluated_commit, profile, intent_versions, recorder) returns exactly the keys result,
records, sha256 and findings, and opens no file. text is a JSON list of 1 to 100 entries. An entry has exactly the
keys dimension, evidence_type, commit, outcome (pass or fail), decision_ref and, for other_model_review, models
(reviewer and implementer, which differ), or, for decision_agent_review, basis and stands_for (human_review,
human_security_review or ai_review (cross-model)). commit is the evaluated commit, and the profile asks, under the
entry's dimension, for ai_review or ai_review (cross-model) (other_model_review) or for the stands_for type. Each
record is an observation of the source class same_lineage_review or decision_agent, never a CI class and never
human_authority; its record_id is the SHA-256 of "review-record", the task, the commit and the entry's canonical
JSON text, joined by line feeds; equal entries make one record. result is "present" or "refused"; on "refused"
records and sha256 are None and findings holds exactly one {reason, detail}, the reason argument (an argument out
of form or an unexpected Exception), json (parse_json refuses the text) or entry (the list or an entry is out of
form, or the profile asks for no such review under the entry's dimension).

The step mappings of a run (task TASK-195): a step of the saved view gets the keys job_id (the databaseId of its job
in the same view) and number (the step's own number), each a positive integer, when and only when both are present and
positive integers; otherwise the step is the old mapping of name and conclusion, never a guess, and nothing is refused
for the absence. Nothing else of the intake or of the manifest changes.

Limits: a log cannot be shown to be that run's from its bytes (the saved log holds no run id), so the line of the commit
and ci_evidence's detect line are content checks only; the highest attempt that exists is not knowable from the texts
given, so an omitted later attempt is not seen; the texts are the caller's fetch, trusted unedited.
Limits of the review records: they record what the caller states about who reviewed what; nothing here checks that
a review happened, who wrote the text, the models or the decision reference (the same limit as approve --class); no
record of the class human_authority is made, so a task whose owner-kept act is set cannot have its human types met
by them; a review under a dimension the profile does not ask for refuses the whole text; an other_model_review
alone, under an entry whose only type is ai_review (cross-model), does not meet that entry; a review binds the
commit and the intent versions, so a later commit needs new reviews; the record_id does not hold the intent
versions; a failed review stays in the log and the governor counts it; whoever writes the log is trusted.
"""
import hashlib
import json
import re

from aieos_bootstrap import ci_evidence
from aieos_bootstrap import evaluation_derive
from aieos_bootstrap import evaluation_sources

_TASK = re.compile(r'TASK-[0-9]+')
_COMMIT = re.compile(r'[0-9a-f]{40}')
_SHA256 = re.compile(r'[0-9a-f]{64}')
_NAME = re.compile(r'run-([1-9][0-9]{0,18})-([1-9][0-9]{0,18})\.(api\.json|view\.json|log)')
_KINDS = ('api.json', 'view.json', 'log')
_LINE = re.compile('\ufeff?[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:[.][0-9]+)?Z(?: (.*))?', re.S)
_JOB = 'checks'
_STEP = 'Fetch the pushed commit, its history and main (no third-party action, no token)'
_API_KEYS = ('id', 'run_attempt', 'head_sha', 'event', 'head_branch', 'status', 'conclusion', 'path')
_VIEW_KEYS = ('databaseId', 'attempt', 'headSha', 'event', 'headBranch', 'status', 'conclusion', 'jobs')
_PAIRS = (('head_sha', 'headSha'), ('event', 'event'), ('head_branch', 'headBranch'), ('status', 'status'),
          ('conclusion', 'conclusion'))
_MAX_DETAIL = 200
_VERSION = re.compile(r'v[0-9]+')
_REVIEW_KEYS = frozenset({'dimension', 'evidence_type', 'commit', 'outcome', 'decision_ref'})
_REVIEW_OWN = {'other_model_review': ('models',), 'decision_agent_review': ('basis', 'stands_for')}
_REVIEW_CLASSES = {'other_model_review': 'same_lineage_review', 'decision_agent_review': 'decision_agent'}
_AI_TYPES = ('ai_review', 'ai_review (cross-model)')
_STANDS_FOR = ('human_review', 'human_security_review', 'ai_review (cross-model)')
_MAX_REVIEWS = 100


class _Refuse(Exception):
    def __init__(self, reason, detail):
        Exception.__init__(self, reason)
        self.reason = reason
        self.detail = detail


def _finding(reason, detail):
    return [{'reason': reason, 'detail': detail[:_MAX_DETAIL]}]


def _intake_refused(reason, detail):
    return {'result': 'refused', 'runs': None, 'files': None, 'findings': _finding(reason, detail)}


def _can_encode(text):
    try:
        text.encode('utf-8')
    except UnicodeEncodeError:
        return False
    return True


def _matches(pattern, value):
    return type(value) is str and pattern.fullmatch(value) is not None


def _positive(value):
    return type(value) is int and value > 0


def _argument_error(files, task_id, evaluated_commit):
    if type(files) is not dict or any(type(k) is not str or type(v) is not str for k, v in files.items()):
        return 'files is not a dict from a text to a text'
    if not _matches(_TASK, task_id):
        return 'task_id is not TASK- and digits'
    if not _matches(_COMMIT, evaluated_commit):
        return 'evaluated_commit is not 40 lowercase hexadecimal characters'
    return None


def _attempts(files):
    """{(id, attempt): {kind: text}} for the given names, or a refusal."""
    found = {}
    for name, text in files.items():
        m = _NAME.fullmatch(name)
        if m is None:
            raise _Refuse('files', 'a name is not one of the three forms: ' + repr(name))
        found.setdefault((int(m.group(1)), int(m.group(2))), {})[m.group(3)] = text
    if not found:
        raise _Refuse('files', 'no file is given')
    for key in sorted(found):
        if set(found[key]) != set(_KINDS):
            raise _Refuse('files', 'run %d attempt %d does not have its three files' % key)
    return found


def _parsed(text, key, kind):
    answer = evaluation_sources.parse_json(text)
    if answer['findings']:
        raise _Refuse('json', 'run %d attempt %d %s: %s' % (key[0], key[1], kind, answer['findings'][0]['detail']))
    return answer['value']


def _need(value, keys, where):
    if type(value) is not dict:
        raise _Refuse('binding', where + ' is not a JSON object')
    for name in keys:
        if name not in value:
            raise _Refuse('binding', where + ' lacks the key ' + name)


def _steps(view, where):
    jobs = view['jobs']
    if type(jobs) is not list:
        raise _Refuse('binding', where + ' jobs is not a list')
    steps = []
    for job in jobs:
        _need(job, ('steps',), where + ' a job')
        if type(job['steps']) is not list:
            raise _Refuse('binding', where + ' steps is not a list')
        job_id = job.get('databaseId')
        for step in job['steps']:
            _need(step, ('name', 'conclusion'), where + ' a step')
            name, conclusion = step['name'], step['conclusion']
            if type(name) is not str or name == '':
                raise _Refuse('binding', where + ' a step has a name that is not a non-empty text')
            if conclusion is not None and type(conclusion) is not str:
                raise _Refuse('binding', where + ' a step has a conclusion that is neither a text nor null')
            mapping = {'name': name, 'conclusion': conclusion}
            number = step.get('number')
            if _positive(job_id) and _positive(number):
                mapping['job_id'] = job_id
                mapping['number'] = number
            steps.append(mapping)
    return steps


def _bound(key, api, view, log):
    """The run mapping of one attempt, after every pair of its two JSON objects and its names agrees."""
    where = 'run %d attempt %d' % key
    _need(api, _API_KEYS, where + ' api')
    _need(view, _VIEW_KEYS, where + ' view')
    for number, mine, theirs in ((key[0], 'id', 'databaseId'), (key[1], 'run_attempt', 'attempt')):
        if type(api[mine]) is not int or type(view[theirs]) is not int or not api[mine] == number == view[theirs]:
            raise _Refuse('binding', '%s: %s, the name and the view %s differ' % (where, mine, theirs))
    for mine, theirs in _PAIRS:
        left, right = api[mine], view[theirs]
        allowed = (str, type(None)) if mine == 'conclusion' else (str,)
        if type(left) not in allowed or type(right) not in allowed or left != right:
            raise _Refuse('binding', '%s: %s and the view %s differ or are not texts' % (where, mine, theirs))
    if type(api['path']) is not str:
        raise _Refuse('binding', where + ' path is not a text')
    return {'run_id': key[0], 'attempt': key[1], 'head_sha': api['head_sha'], 'event': api['event'],
            'head_branch': api['head_branch'], 'workflow_path': api['path'], 'status': api['status'],
            'conclusion': api['conclusion'], 'steps': _steps(view, where + ' view'), 'log': log}


def _names_the_commit(log, commit):
    wanted = '  SHA: ' + commit
    for line in log.split('\n'):
        if line.endswith('\r'):
            line = line[:-1]
        parts = line.split('\t', 2)
        if len(parts) != 3 or parts[0] != _JOB or parts[1] != _STEP:
            continue
        m = _LINE.fullmatch(parts[2])
        if m is not None and m.group(1) == wanted:
            return True
    return False


def _intake(files, task_id, evaluated_commit):
    found = _attempts(files)
    for name in sorted(files):
        if not _can_encode(files[name]):
            raise _Refuse('plain', 'a text cannot be written as UTF-8: ' + name)
    runs = []
    for key in sorted(found):
        api = _parsed(found[key]['api.json'], key, 'api.json')
        view = _parsed(found[key]['view.json'], key, 'view.json')
        runs.append((key, api, view))
    mappings = [_bound(key, api, view, found[key]['log']) for key, api, view in runs]
    chosen = [r for r in mappings if ci_evidence.eligible_run(r, task_id, evaluated_commit)]
    if not chosen:
        raise _Refuse('run', 'no eligible run')
    eligible = {(r['run_id'], r['attempt']) for r in chosen}
    for run_id in sorted({r['run_id'] for r in chosen}):
        given = sorted(attempt for number, attempt in found if number == run_id)
        if given != list(range(1, len(given) + 1)) or any((run_id, attempt) not in eligible for attempt in given):
            raise _Refuse('attempts', 'run %d does not give every attempt from 1 as an eligible one' % run_id)
    for r in chosen:
        if not _names_the_commit(r['log'], evaluated_commit):
            raise _Refuse('binding', 'run %d attempt %d: no line of the checkout step names the commit'
                          % (r['run_id'], r['attempt']))
    listed = [{'name': name, 'sha256': hashlib.sha256(files[name].encode('utf-8')).hexdigest()} for name in sorted(files)]
    return {'result': 'present', 'runs': chosen, 'files': listed, 'findings': []}


def read_ci_data(files, task_id, evaluated_commit):
    """The eligible run mappings and the file hashes of the saved CI data, or the refusal."""
    try:
        error = _argument_error(files, task_id, evaluated_commit)
        if error is not None:
            return _intake_refused('argument', error)
        return _intake(files, task_id, evaluated_commit)
    except _Refuse as refused:
        return _intake_refused(refused.reason, refused.detail)
    except Exception as exc:
        return _intake_refused('argument', 'an unexpected error: ' + type(exc).__name__)


def _reviews_refused(reason, detail):
    return {'result': 'refused', 'records': None, 'sha256': None, 'findings': _finding(reason, detail)}


def _filled(value):
    return type(value) is str and value != ''


def _profile_entry(item):
    return (type(item) is dict and set(item) == {'dimension', 'evidence_types'} and _filled(item['dimension'])
            and type(item['evidence_types']) is list and all(type(kind) is str for kind in item['evidence_types']))


def _reviews_argument_error(text, task_id, evaluated_commit, profile, intent_versions, recorder):
    if type(text) is not str or not _can_encode(text):
        return 'text is not a str that UTF-8 can write'
    if not _matches(_TASK, task_id):
        return 'task_id is not TASK- and digits'
    if not _matches(_COMMIT, evaluated_commit):
        return 'evaluated_commit is not 40 lowercase hexadecimal characters'
    if type(profile) is not list or not all(_profile_entry(item) for item in profile):
        return 'profile is not a list of mappings of a dimension and its evidence types'
    if type(intent_versions) is not dict or not all(
            _filled(k) and _can_encode(k) and _matches(_VERSION, v) for k, v in intent_versions.items()):
        return 'intent_versions does not map ids to versions v and digits'
    if not _filled(recorder) or not _can_encode(recorder):
        return 'recorder is not a non-empty text that UTF-8 can write'
    return None


def _entry_error(entry, evaluated_commit, profile):
    """The first thing wrong with one review entry as a short text, or None."""
    if type(entry) is not dict:
        return 'it is not a JSON object'
    kind = entry.get('evidence_type')
    if type(kind) is not str or kind not in _REVIEW_OWN:
        return 'its evidence_type is not other_model_review or decision_agent_review'
    if set(entry) != _REVIEW_KEYS.union(_REVIEW_OWN[kind]):
        return 'its keys are not exactly those of ' + kind
    for name in ('dimension', 'decision_ref'):
        if not _filled(entry[name]):
            return 'its ' + name + ' is not a non-empty text'
    if entry['outcome'] not in ('pass', 'fail'):
        return 'its outcome is not pass or fail'
    if entry['commit'] != evaluated_commit:
        return 'its commit is not the evaluated commit'
    if kind == 'other_model_review':
        models = entry['models']
        if not (type(models) is dict and set(models) == {'reviewer', 'implementer'} and _filled(models['reviewer'])
                and _filled(models['implementer']) and models['reviewer'] != models['implementer']):
            return 'its models are not a reviewer and an implementer, non-empty texts that differ'
        wanted = _AI_TYPES
    else:
        if not _filled(entry['basis']):
            return 'its basis is not a non-empty text'
        if type(entry['stands_for']) is not str or entry['stands_for'] not in _STANDS_FOR:
            return 'its stands_for is not a type this review can stand for'
        wanted = (entry['stands_for'],)
    if not any(item['dimension'] == entry['dimension'] and any(k in item['evidence_types'] for k in wanted)
               for item in profile):
        return 'the profile asks for no such review under its dimension'
    return None


def read_reviews(text, task_id, evaluated_commit, profile, intent_versions, recorder):
    """The review records of a reviews text and its SHA-256, or the refusal."""
    try:
        error = _reviews_argument_error(text, task_id, evaluated_commit, profile, intent_versions, recorder)
        if error is not None:
            return _reviews_refused('argument', error)
        answer = evaluation_sources.parse_json(text)
        if answer['findings']:
            return _reviews_refused('json', answer['findings'][0]['detail'])
        entries = answer['value']
        if type(entries) is not list or not 1 <= len(entries) <= _MAX_REVIEWS:
            return _reviews_refused('entry', 'the text is not a list of 1 to %d entries' % _MAX_REVIEWS)
        records, seen = [], set()
        for number, entry in enumerate(entries, 1):
            error = _entry_error(entry, evaluated_commit, profile)
            if error is not None:
                return _reviews_refused('entry', 'entry %d: %s' % (number, error))
            canon = json.dumps(entry, sort_keys=True, separators=(',', ':'), ensure_ascii=False)
            if canon in seen:
                continue
            seen.add(canon)
            kind = entry['evidence_type']
            ident = hashlib.sha256('\n'.join(('review-record', task_id, evaluated_commit, canon))
                                   .encode('utf-8')).hexdigest()
            record = {'record_id': ident, 'fact_kind': 'observation', 'source_class': _REVIEW_CLASSES[kind],
                      'recorder': recorder, 'subject': task_id, 'commit': evaluated_commit,
                      'intent_versions': dict(intent_versions)}
            for name in ('evidence_type', 'dimension', 'outcome', 'decision_ref') + _REVIEW_OWN[kind]:
                record[name] = entry[name]
            records.append(record)
        return {'result': 'present', 'records': records,
                'sha256': hashlib.sha256(text.encode('utf-8')).hexdigest(), 'findings': []}
    except Exception as exc:
        return _reviews_refused('argument', 'an unexpected error: ' + type(exc).__name__)


def _manifest_refused(reason, detail):
    return {'result': 'refused', 'text': None, 'sha256': None, 'record': None, 'findings': _finding(reason, detail)}


def _manifest_argument_error(task_id, evaluated_commit, policy_ref, contract_sha256, provenance, ci, files, recorder):
    if not _matches(_TASK, task_id):
        return 'task_id is not TASK- and digits'
    if not _matches(_COMMIT, evaluated_commit):
        return 'evaluated_commit is not 40 lowercase hexadecimal characters'
    if not _matches(_COMMIT, policy_ref):
        return 'policy_ref is not 40 lowercase hexadecimal characters'
    if not _matches(_SHA256, contract_sha256):
        return 'contract_sha256 is not 64 lowercase hexadecimal characters'
    if type(provenance) is not list:
        return 'provenance is not a list'
    if type(ci) is not dict:
        return 'ci is not a dict'
    if type(files) is not list:
        return 'files is not a list'
    if type(recorder) is not str or recorder == '' or not _can_encode(recorder):
        return 'recorder is not a non-empty text that UTF-8 can write'
    return None


def manifest(task_id, evaluated_commit, policy_ref, contract_sha256, provenance, ci, files, recorder,
             reviews_sha256=None):
    """The manifest text, its SHA-256 and its record, or the refusal."""
    try:
        error = _manifest_argument_error(task_id, evaluated_commit, policy_ref, contract_sha256, provenance, ci, files,
                                         recorder)
        if error is None and reviews_sha256 is not None and not _matches(_SHA256, reviews_sha256):
            error = 'reviews_sha256 is not 64 lowercase hexadecimal characters'
        if error is not None:
            return _manifest_refused('argument', error)
        for name, value in (('provenance', provenance), ('ci', ci), ('files', files)):
            problem = evaluation_derive.plain_data_problem(value)
            if problem is not None:
                return _manifest_refused('plain', name + ': ' + problem['detail'])
        held = {'task_id': task_id, 'evaluated_commit': evaluated_commit, 'policy_ref': policy_ref,
                'contract_sha256': contract_sha256, 'provenance': provenance, 'ci': ci, 'files': files}
        if reviews_sha256 is not None:
            held['reviews_sha256'] = reviews_sha256
        try:
            text = json.dumps(held, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False)
        except ValueError as exc:
            return _manifest_refused('plain', 'the text cannot be made: ' + type(exc).__name__)
        if not _can_encode(text):
            return _manifest_refused('plain', 'the text cannot be written as UTF-8')
        digest = hashlib.sha256(text.encode('utf-8')).hexdigest()
        record_id = hashlib.sha256('\n'.join(('evaluation-manifest', task_id, evaluated_commit, digest))
                                   .encode('utf-8')).hexdigest()
        record = {'record_id': record_id, 'fact_kind': 'observation', 'source_class': 'deterministic_tool_local',
                  'recorder': recorder, 'subject': task_id, 'evidence_type': 'evaluation_manifest',
                  'commit': evaluated_commit, 'refers_to': digest, 'basis': [text]}
        return {'result': 'present', 'text': text, 'sha256': digest, 'record': record, 'findings': []}
    except Exception as exc:
        return _manifest_refused('argument', 'an unexpected error: ' + type(exc).__name__)
