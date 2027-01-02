"""The loader of the evaluation sources (task TASK-158; BT3b-2c-1 of DEF-0136 and DEF-0152; decisions D-7059 to D-7078;
the own files of another project: task TASK-402, DEF-0271).

Three public functions. The module starts no process of its own, opens no file, reads no clock, no environment and no
network, and writes nothing. It reads the repository only through base_files.read_file, through base_inputs.contract_at
and through the two helpers of evaluation that evaluate_task uses for the task's change (evaluation._task_commits and
evaluation._changed_paths, and evaluation._Stop which they raise) and, for a project's own files, through
project_rules.read and project_constitution.read (below); the seam read (default gitread.run) is passed to all
of them.

load_sources(repo, policy_ref, evaluated_commit, task_id, ci_logs, read=None, max_commits=1000, *, pin=None) returns a
mapping. With a pin (64 lowercase hexadecimal characters; ci_logs must then be None) the pin is not taken from logs:
pinned_governor is not called, governor.py at policy_ref is checked against the given pin, and the provenance entry of the
pin is {pin: given, value} (task TASK-167: the replay holds no CI log). The mapping has
exactly the keys result, sources, changed_paths, provenance and findings. result is present or refused. On present:
sources holds the twelve keys of eval_inputs, in the order of eval_inputs._GAPS, and then levels and p_cred where
the policy file holds them; changed_paths is the sorted list
without duplicate of the task's change at evaluated_commit; provenance lists the facts that only the loader knows (the
path, the commit, the blob id and the sha256 of the UTF-8 bytes of each of the three files read at policy_ref, then the
pin, then the SHA-256 of the contract with the evaluated commit, then the same four facts of the file of each id of
traces_to in its order, each followed by the files of the requirements it names, where a file that was read before has
no second entry, then, when the versions are mapped, those facts of the decision matrix where there is a path key, of
the file of each id key that was not read before, in sorted order and followed in the same way, and of the file of
each path in sorted order, and
last the note on intent_versions); findings is []. The source intent_versions is the map of each entity of
the contract to its version (for an id the one in its file, for a path the one intent_map.map_intent_versions gives), or
None when the contract names no entity: an open gap that eval_inputs refuses, which a result present does not close
(DEF-0156). On refused: sources and changed_paths are None, provenance is [] and findings is exactly ONE {reason,
detail}; the answer is never partial. The reasons are a closed set: argument, read, policy, rules, pin, governor, git,
contract, intent, plain. The order of the checks is: the arguments; the three reads (the policy file, the risk-rules
file, governor.py); the parse of the policy; policy_version and risk_rules; level_version; the pin; ruleset_version; the
task's change; evidence_comparison; the contract; its traces_to entries (the refused forms, then the entries that are no
id, then the files of its ids); its intent entities. The first refusal ends these
steps. Every answer, present or refused, is then checked once with evaluation_derive.plain_data_problem; a finding
there gives a refusal with the reason plain (that refusal is not checked again).

The contract is read at evaluated_commit by base_inputs.contract_at (a refusal there: reason contract). A traces_to
that holds an ADR id, a path into the intent folder (intent_files.names_an_intent_file) or an id written another way
(intent_files.is_an_id_written_another_way) is refused first. Then each other entry that is a text and no id is cut at its
first "#" and read by base_files.read_file at evaluated_commit, and one that gives no file there is refused; the text is
not used and no provenance entry is added for it.
For each REQ or SPEC id of traces_to, its file, and for a specification the file of each requirement it names, is read at
policy_ref, with or without intent_versions; an absent file and a file that a rule of specification 2 section 10a
refuses are refused. Each requirement counted that has an evidence_profile adds {id: the traced id, add} to the source
requirement_profiles, and a profile that the policy file gives under the id of a requirement counted through a
specification is added under that specification's id too; where the policy file marks requirement_profiles gap, the
source stays None. The number of files read for the traced ids and for the traced entries that are no id has no bound of
its own: the contract's size, each specification's size and the limits of base_files bound it.
input_state.intent_versions names each entity by its id with the version of its file, or by its file's path with the
SHA-256 of its bytes. An absent input_state, or one without intent_versions, or an empty one, leaves the source None;
an input_state or an intent_versions of another type than a mapping, and more than 100 entities, are refused. The path
keys, where there is one, are mapped by intent_map.map_intent_versions from docs/pre-genesis/decision-matrix.md read at
policy_ref. The file of each id key is read at policy_ref, and for a specification the file of each requirement it
names: an absent file and a file that a rule of specification 2 section 10a refuses are refused, and so is an id key
whose value is not the version in its file. No version of a requirement that is no key is compared. Each path's file is
then read at policy_ref and must hash to the value of the contract,
else it is stale. Every failure of these steps is a refusal with the reason intent. The contract's SHA-256 is not
compared here with the one that its task approval records.

The three files are read at policy_ref: docs/specs/evaluation-policy-gov-aieos.md gives owner_kept_rules, articles,
default_profiles, requirement_profiles, delegation and auto_accept (the traced ids add to requirement_profiles), and
levels where the file holds that key: the sources then hold it too, after the twelve, and level_version is derived from
it; without the key the answer is as before (task TASK-365); where the file also holds the p_cred line, the sources hold
p_cred after levels (task TASK-366);
the risk-rules file gives policy_version (the one line of the section 3 block) and risk_rules, passed on in the form
scope_reconcile.rules_from_policy gives them, {match, class}; a rule out of form (a refused rule), and an empty list,
refuse the whole read. governor.py gives ruleset_version by evaluation_derive.ruleset_version, checked against the pin.
For these three files a missing file and a refused read are ONE refusal, reason read.

A project with rules of its own (task TASK-402). Before the three files project_rules.read looks for them in
project.yaml of the project-state directory at policy_ref. "absent", as in gov-AIEOS, goes on as said above. "refused"
refuses, with the reason rules, or read where the file was not read, and is never taken for "absent". "present" means
that neither the policy file nor the risk-rules file of gov-AIEOS is read, though they may be there, and that the
sources are these:
- policy_version and risk_rules from project.yaml, with the rules of its marked parts and the floor; a file with the key
  default_profiles is refused, since nothing reads that key yet and it can ask for more than is asked here;
- articles from constitution.yaml, each that has an evidence_required, one without a scope for every path; a file that
  is out of form or missing refuses with the reason policy, also where the constitution of gov-AIEOS is there, and one
  that was not read with the reason read;
- default_profiles for low and medium, as assurance-model.md section 5 gives them to every project. What high and
  critical ask for in another project is open (CR-001 E10), so a change of such a class has no profile and gets no
  decision;
- owner_kept_rules [], requirement_profiles [] before the traced ids, delegation False and auto_accept False for each
  class, so that nobody decides in the person's place. An owner-kept rule only takes a change from the decision agent
  and from automatic acceptance; both are off here, so the governor decides the same with such a rule and without one.
  No levels, so each class is at L1.
Large and small letters: each scope, and each rule for a path that some rule meets as it is written, gets the changed
paths that it meets only when letters are taken as equal; so that can raise a class or add an article, never the other
way. A path stands there as a pattern, and one at the root, or with a star in its name, can meet other paths too: where
it would so meet a changed path that the rule or the scope does not meet, the load is refused with the reason rules.
In provenance the two files take the place of the policy file and the risk-rules file, and where articles ask for no
evidence, since their check is deterministic, a note with their ids follows: no check of them runs in another project.
Limits: governor.py is still read in the evaluated project and checked against the pin, so the evaluation of a project
that does not hold it ends there with the reason read (task 6 of piece B of docs/plan/v0.2-plan.md); the decision matrix
of gov-AIEOS is looked for there too where a contract names a path in its intent_versions; an article's applicability by
the type of the task is not read, so it then counts for each task; a name with many stars in a pattern can take very
long (DEF-0271).
In every project a change of project.yaml or constitution.yaml in the project-state directory, in any letters, is
refused, also when it is the change that first puts rules there. This is asked right after the task's change is known,
and the reason is policy where no step before it refuses.

F1, by name: evaluation_derive.plain_data_problem assumes tree-shaped input; it keeps no identity of the containers it
walks. This module meets that by construction: every value it passes on is a fresh result of a text parser or is made
here, never a container that a caller gave or that two sources share. One exception: rules_from_policy copies its
refused rule with a shallow copy, so such copies share one list; no such copy is passed on, because a refused rule
refuses the read.

pinned_governor(ci_logs) returns {value, findings}: the pinned hash of governor.py that the CI printed as the echo of the
job environment, in the saved logs of gh run view --log (job TAB step TAB timestamp and message). Every log must be in
that form, must hold a line of the job checks whose message is exactly two spaces, the name, a colon, a space and
64 lowercase hex characters, and every such line of every log must give the same hex. The step is not checked; the
logs of the runs of the evaluated commit are chosen by the caller.

parse_json(text) returns {value, findings}: a pure parser of JSON text that refuses NaN, Infinity, -Infinity, a repeated
key in one object and anything evaluation_derive.plain_data_problem refuses; a decoded key or string that holds a lone
surrogate, which UTF-8 cannot write, is refused with the reason plain.

The detail of a refusal is cut at 200 characters (_MAX_DETAIL). A finding of _belongs that the walk of the task's
commits passes on (a trailer finding, or a message with no body; evaluation._task_commits) names the commit first
('git: commit <id>: ', 54 characters), so less of its own text is kept (KNOWN LIMIT (2) of docs/tasks/TASK-304.yaml).

No function raises an Exception; an Exception inside the walk of the task's change is a refusal with the reason git.
"""
import hashlib
import json
import re

from aieos_bootstrap import base_files
from aieos_bootstrap import base_inputs
from aieos_bootstrap import evaluation
from aieos_bootstrap import evaluation_derive
from aieos_bootstrap import evaluation_policy
from aieos_bootstrap import gitread
from aieos_bootstrap import governor
from aieos_bootstrap import intent_files
from aieos_bootstrap import intent_map
from aieos_bootstrap import project_constitution
from aieos_bootstrap import project_rules
from aieos_bootstrap import scope_reconcile

POLICY_PATH = 'docs/specs/evaluation-policy-gov-aieos.md'
RISK_PATH = scope_reconcile.POLICY_PATH
GOVERNOR_PATH = 'src/aieos_bootstrap/governor.py'
DM_PATH = 'docs/pre-genesis/decision-matrix.md'
OWN_FILES = (project_rules.POLICY_FILE, project_constitution.CONSTITUTION_FILE)
JOB = 'checks'
_MAX_ENTITIES = 100
_COMMIT = re.compile(r'[0-9a-f]{40}')
_TASK = re.compile(r'TASK-[0-9]+')
_STAMP = re.compile('\ufeff?[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:[.][0-9]+)?Z(?: (.*))?', re.S)
_PIN_MESSAGE = re.compile(r'  AIEOS_PINNED_GOVERNOR: ([0-9a-f]{64})')
_VERSION_LINE = re.compile(r'policy_version: (\S+)')
_PIN = re.compile(r'[0-9a-f]{64}')
_RISKS = ('low', 'medium', 'high', 'critical')
_SOURCES = ('intent_versions', 'owner_kept_rules', 'articles', 'default_profiles', 'requirement_profiles',
            'evidence_comparison', 'delegation', 'auto_accept', 'level_version', 'ruleset_version', 'policy_version',
            'risk_rules')
_POLICY_KEYS = ('owner_kept_rules', 'articles', 'default_profiles', 'requirement_profiles', 'delegation', 'auto_accept')
_MAX_DETAIL = 200


class _Refuse(Exception):
    """A refusal found inside a step: its reason and detail (not a ValueError, so no handler for one takes it)."""

    def __init__(self, reason, detail):
        Exception.__init__(self, reason)
        self.reason = reason
        self.detail = str(detail)[:_MAX_DETAIL]


class _Reject(Exception):
    """A refusal raised by a hook of the JSON parser: its reason (not a ValueError, so json's own handler never takes it)."""

    def __init__(self, reason):
        Exception.__init__(self, reason)
        self.reason = reason


def _refused(reason, detail):
    return {'result': 'refused', 'sources': None, 'changed_paths': None, 'provenance': [],
            'findings': [{'reason': reason, 'detail': str(detail)[:_MAX_DETAIL]}]}


def _argument_error(repo, policy_ref, evaluated_commit, task_id, ci_logs, read, max_commits, pin):
    """The first malformed argument as a short text, or None."""
    if type(policy_ref) is not str or _COMMIT.fullmatch(policy_ref) is None:
        return 'policy_ref is not 40 lowercase hexadecimal characters'
    if type(evaluated_commit) is not str or _COMMIT.fullmatch(evaluated_commit) is None:
        return 'evaluated_commit is not 40 lowercase hexadecimal characters'
    if policy_ref == evaluated_commit:
        return 'policy_ref equals evaluated_commit'
    if type(task_id) is not str or _TASK.fullmatch(task_id) is None:
        return 'task_id is not TASK- and digits'
    if pin is None:
        if type(ci_logs) is not list or any(type(log) is not str for log in ci_logs):
            return 'ci_logs is not a list of texts'
    elif type(pin) is not str or _PIN.fullmatch(pin) is None:
        return 'pin is not 64 lowercase hexadecimal characters'
    elif ci_logs is not None:
        return 'ci_logs is given together with a pin'
    if read is not None and not callable(read):
        return 'read is not callable'
    if type(max_commits) is not int or not 1 <= max_commits <= 10000:
        return 'max_commits is not an int from 1 to 10000'
    why = gitread.form_error(repo, ['rev-parse', '--verify', '--end-of-options', policy_ref], base_files.TIMEOUT)
    if why is not None:
        return 'repo: ' + why
    return None


def _read(repo, policy_ref, path, read, provenance):
    """The text of one file at policy_ref, or a refusal; the provenance entry is added."""
    value, findings = base_files.read_file(repo, policy_ref, path, read)
    if value is None:
        raise _Refuse('read', findings[0] if findings else path + ' was not read')
    text = value['text']
    provenance.append({'path': path, 'commit': policy_ref, 'blob': value['blob'],
                       'sha256': hashlib.sha256(text.encode('utf-8')).hexdigest()})
    return text


def _rule_in_form(rule):
    return (type(rule) is dict and set(rule) == {'match', 'class'} and rule['class'] in _RISKS
            and type(rule['match']) is list and bool(rule['match']) and all(type(m) is str for m in rule['match']))


def _risk_sources(text):
    """policy_version and risk_rules from the text of the risk-rules file."""
    block = scope_reconcile.policy_block(text)
    if block is None:
        raise _Refuse('rules', 'the risk-rules file has no section 3 block')
    versions = [m.group(1) for m in (_VERSION_LINE.fullmatch(line) for line in block) if m is not None]
    if len(versions) != 1:
        raise _Refuse('rules', 'the block has %d policy_version lines, not one' % len(versions))
    rules = scope_reconcile.rules_from_policy(text)
    if type(rules) is not list or not rules:
        raise _Refuse('rules', 'the risk rules are an empty list')
    for n, rule in enumerate(rules, 1):
        if not _rule_in_form(rule):
            raise _Refuse('rules', 'risk rule %d is refused' % n)
    return versions[0], rules


def _walk(repo, task_id, evaluated_commit, read, max_commits):
    """The sorted list without duplicate of the task's change, by the helpers that evaluate_task uses."""
    run = gitread.run if read is None else read
    try:
        commits = evaluation._task_commits(run, repo, task_id, evaluated_commit, max_commits)
        return evaluation._changed_paths(run, repo, commits)
    except evaluation._Stop as stop:
        raise _Refuse('git', stop.findings[0] if stop.findings else stop.reason)
    except Exception as exc:
        raise _Refuse('git', 'git: ' + type(exc).__name__)


def _intent_read(repo, policy_ref, path, read, provenance):
    """_read, its refusal given the reason intent."""
    try:
        return _read(repo, policy_ref, path, read, provenance)
    except _Refuse as refusal:
        raise _Refuse('intent', refusal.detail)


def _traced_profiles(traces, policy_profiles, text_at):
    """The requirement profiles that the traced requirement and specification ids bring, each under the traced id and in
    containers of its own (F1)."""
    added = []
    for entry in traces:
        if intent_files.kind_of(entry) is None:
            continue
        found, finding = intent_files.profiles_of(entry, text_at)
        if finding is not None:
            raise _Refuse('intent', finding)
        added.extend({'id': entry, 'add': add} for _, add in found)
        if intent_files.kind_of(entry) == 'specification':
            # profiles_of has read and parsed this file, so text_at holds it and parse raises nothing
            named = intent_files.parse(text_at(intent_files.path_of(entry))[0], entry)['traces_to']
            added.extend({'id': entry, 'add': [dict(e, evidence_types=list(e['evidence_types'])) for e in own['add']]}
                         for requirement in named for own in policy_profiles if own['id'] == requirement)
    return added


def _intent(repo, policy_ref, evaluated_commit, task_id, read, provenance, profiles=None):
    """The source intent_versions and its note: the mapped versions of the contract's entities, or None for a
    contract that names none; the provenance entries of the contract and of every file read for an id or for
    intent_versions are added (a traced entry that is no id is read and adds none), and to profiles, which holds the
    policy file's requirement profiles, those that the traced ids bring."""
    value, findings = base_inputs.contract_at(repo, evaluated_commit, task_id, read)
    if value is None:
        raise _Refuse('contract', findings[0])
    contract, digest = value
    provenance.append({'contract': digest, 'commit': evaluated_commit})
    traces = contract.get('traces_to')
    traces = traces if type(traces) is list else []
    for entry in traces:
        if intent_files.kind_of(entry) == 'adr':
            raise _Refuse('intent', 'traces_to holds the ADR id ' + entry)
        if intent_files.names_an_intent_file(entry):
            raise _Refuse('intent', 'traces_to names a file of the intent folder by its path: ' + entry)
        if intent_files.is_an_id_written_another_way(entry):
            raise _Refuse('intent', 'traces_to holds an id written another way: ' + entry)
    for entry in traces:
        if type(entry) is str and intent_files.kind_of(entry) is None:
            value, findings = base_files.read_file(repo, evaluated_commit, entry.split('#', 1)[0], read)
            if value is None:
                raise _Refuse('intent', 'traces_to names no file that is read at the evaluated commit: %s (%s)'
                              % (entry, findings[0]))
    texts = {}

    def text_at(path):
        """(text, None), or (None, why), of the file at policy_ref, read once."""
        if path not in texts:
            try:
                texts[path] = _intent_read(repo, policy_ref, path, read, provenance)
            except _Refuse as refusal:
                return None, refusal.detail
        return texts[path], None

    profiles = [] if profiles is None else profiles
    profiles.extend(_traced_profiles(traces, profiles, text_at))
    gap = {'source': 'intent_versions', 'state': 'open gap: the contract names no entity'}
    if 'input_state' not in contract:
        return None, gap
    state = contract['input_state']
    if type(state) is not dict:
        raise _Refuse('intent', 'input_state is not a mapping')
    if 'intent_versions' not in state or state['intent_versions'] == {}:
        return None, gap
    entities = state['intent_versions']
    if type(entities) is not dict:
        raise _Refuse('intent', 'intent_versions is not a mapping')
    if len(entities) > _MAX_ENTITIES:
        raise _Refuse('intent', 'intent_versions names over %d entities' % _MAX_ENTITIES)
    ids = sorted(k for k in entities if intent_files.kind_of(k) is not None)
    paths = {k: v for k, v in entities.items() if k not in ids}
    versions = {}
    if paths:
        dm_text = _intent_read(repo, policy_ref, DM_PATH, read, provenance)
        answer = intent_map.map_intent_versions(paths, dm_text)
        if answer['value'] is None:
            finding = answer['findings'][0]
            raise _Refuse('intent', '%s: %s' % (finding['reason'], finding['detail']))
        versions.update(answer['value'])
    for ident in ids:
        text, why = text_at(intent_files.path_of(ident))
        if why is not None:
            raise _Refuse('intent', why)
        version, finding = intent_files.version_of(ident, text, text_at)
        if finding is not None:
            raise _Refuse('intent', finding)
        if version != entities[ident]:
            raise _Refuse('intent', 'stale: the version at policy_ref differs from the contract: ' + ident)
        versions[ident] = version
    for path in sorted(paths):
        text = _intent_read(repo, policy_ref, path, read, provenance)
        if hashlib.sha256(text.encode('utf-8')).hexdigest() != entities[path]:
            raise _Refuse('intent', 'stale: the bytes at policy_ref differ from the contract: ' + path)
    note = {'source': 'intent_versions', 'state': 'mapped', 'versions': dict(versions)}
    return dict(versions), note


def _stated(answer, reason):
    """The answer of a reader of a project's own file unless it is refused; the reason is read where its finding begins
    with what was read and not with the file's path, by which both readers say that the file was not read."""
    if answer['result'] == 'refused':
        found = answer['findings'][0]
        raise _Refuse('read' if found.startswith(('policy: ', 'constitution: ')) else reason, found)
    return answer


def _own(repo, policy_ref, read, provenance):
    """(the text of the risk rules, the sources of _POLICY_KEYS) of a project with rules of its own at policy_ref, or
    None for one that states none; what is refused, and why these values, is in the module docstring."""
    rules = _stated(project_rules.read(repo, policy_ref, read), 'rules')
    if rules['result'] == 'absent':
        return None
    policy_text = _read(repo, policy_ref, OWN_FILES[0], read, provenance)
    if any(line.startswith('default_profiles:') for line in policy_text.splitlines()):
        raise _Refuse('policy', OWN_FILES[0] + ': the key default_profiles is not read yet, so what it asks for would '
                                               'not be asked for; take it out')
    own = _stated(project_constitution.read(repo, policy_ref, read), 'policy')
    if own['result'] == 'absent':
        raise _Refuse('policy', OWN_FILES[1] + ' is missing; a project without articles needs two lines there, '
                                               '"version: v1" and "constitution: []"')
    _read(repo, policy_ref, OWN_FILES[1], read, provenance)
    asked = project_constitution.evidence_of(own)
    silent = [a['id'] for a in own['articles'] if a['id'] not in asked]
    if silent:
        why = 'no evidence is asked for: their check is deterministic, and no check of them runs here'
        provenance.append({'source': 'articles', 'state': why, 'ids': silent})
    return rules['text'], {
        'owner_kept_rules': [], 'requirement_profiles': [], 'delegation': False,
        'articles': [{'id': a['id'], 'scope': ['**'] if a['scope'] is None else list(a['scope']['paths']),
                      'evidence_required': asked[a['id']]} for a in own['articles'] if a['id'] in asked],
        'default_profiles': {
            'low': [{'dimension': 'functional', 'evidence_types': ['build', 'lint']}],
            'medium': [{'dimension': 'functional', 'evidence_types': ['unit_test']},
                       {'dimension': 'architecture', 'evidence_types': ['deterministic_rule']}]},
        'auto_accept': {name: False for name in _RISKS}}


def _widened(patterns, paths, changed):
    """The patterns, and behind them each of the paths that they meet only when large and small letters are taken as
    equal. Such a path stands there as a pattern; one that so meets another of the changed paths refuses the load."""
    met = {path for path in changed if any(governor.matches(p, path) for p in patterns)}
    more = [path for path in paths if path not in met
            and any(governor.matches(p.casefold(), path.casefold()) for p in patterns)]
    for path in changed:
        if path not in met and path not in more and any(governor.matches(p, path) for p in more):
            raise _Refuse('rules', 'a path that a rule or a scope meets only in other letters would, as a pattern, '
                                   'meet this one too: ' + path)
    return patterns + more


def _load(repo, policy_ref, evaluated_commit, task_id, ci_logs, read, max_commits, pin):
    why = _argument_error(repo, policy_ref, evaluated_commit, task_id, ci_logs, read, max_commits, pin)
    if why is not None:
        raise _Refuse('argument', why)
    provenance = []
    own = _own(repo, policy_ref, read, provenance)
    if own is None:
        policy_text = _read(repo, policy_ref, POLICY_PATH, read, provenance)
        risk_text = _read(repo, policy_ref, RISK_PATH, read, provenance)
    governor_text = _read(repo, policy_ref, GOVERNOR_PATH, read, provenance)
    if own is None:
        parsed = evaluation_policy.read_evaluation_policy(policy_text)
    else:
        risk_text, parsed = own[0], {'result': 'present', 'sources': own[1]}
    if parsed['result'] != 'present':
        finding = parsed['findings'][0]
        line = 'none' if finding['line'] is None else finding['line']
        raise _Refuse('policy', 'policy: %s line %s' % (finding['reason'], line))
    policy_version, risk_rules = _risk_sources(risk_text)
    levels = parsed['sources'].get('levels')
    p_cred = parsed['sources'].get('p_cred')
    level = evaluation_derive.level_version(policy_version, levels)
    if level['value'] is None:
        raise _Refuse('rules', level['findings'][0]['detail'])
    if pin is None:
        printed = pinned_governor(ci_logs)
        if printed['value'] is None:
            raise _Refuse('pin', printed['findings'][0]['detail'])
        value = printed['value']
        origin = {'pin': 'ci_log', 'value': value, 'logs': len(ci_logs)}
    else:
        value = pin
        origin = {'pin': 'given', 'value': value}
    ruleset = evaluation_derive.ruleset_version(governor_text.encode('utf-8'), value)
    if ruleset['value'] is None:
        finding = ruleset['findings'][0]
        raise _Refuse('governor', finding['detail'])
    paths = _walk(repo, task_id, evaluated_commit, read, max_commits)
    for path in paths:
        if path.casefold() in OWN_FILES:
            raise _Refuse('policy', 'the task changes the rules or the constitution of its own project: ' + path)
    sources = {'intent_versions': None}
    for key in _POLICY_KEYS:
        sources[key] = parsed['sources'][key]
    sources['evidence_comparison'] = evaluation_derive.evidence_comparison(paths)
    sources['level_version'] = level['value']
    sources['ruleset_version'] = ruleset['value']
    sources['policy_version'] = policy_version
    sources['risk_rules'] = risk_rules
    if own is not None:
        met = [path for path in paths if any(governor.matches(m, path) for rule in risk_rules for m in rule['match'])]
        sources['risk_rules'] = [dict(rule, match=_widened(rule['match'], met, paths)) for rule in risk_rules]
        sources['articles'] = [dict(a, scope=_widened(a['scope'], paths, paths)) for a in sources['articles']]
    provenance.append(origin)
    profiles = list(sources['requirement_profiles'] or ())
    sources['intent_versions'], note = _intent(repo, policy_ref, evaluated_commit, task_id, read, provenance, profiles)
    if sources['requirement_profiles'] is not None:
        sources['requirement_profiles'] = profiles
    provenance.append(note)
    ordered = {key: sources[key] for key in _SOURCES}
    if levels is not None:
        ordered['levels'] = levels
    if p_cred is not None:
        ordered['p_cred'] = p_cred
    return {'result': 'present', 'sources': ordered, 'changed_paths': paths, 'provenance': provenance, 'findings': []}


def load_sources(repo, policy_ref, evaluated_commit, task_id, ci_logs, read=None, max_commits=1000, *, pin=None):
    try:
        try:
            answer = _load(repo, policy_ref, evaluated_commit, task_id, ci_logs, read, max_commits, pin)
        except _Refuse as refusal:
            answer = _refused(refusal.reason, refusal.detail)
        except Exception as exc:
            answer = _refused('argument', 'an unexpected error: ' + type(exc).__name__)
        problem = evaluation_derive.plain_data_problem(answer)
        if problem is not None:
            return _refused('plain', problem['detail'])
        return answer
    except Exception as exc:
        return _refused('argument', 'an unexpected error: ' + type(exc).__name__)


def _pin_refused(detail):
    return {'value': None, 'findings': [{'reason': 'pin', 'detail': detail[:_MAX_DETAIL]}]}


def _log_pins(log, number):
    """The pin values of one log (the lines of the job checks whose message is the pin line), or a refusal text."""
    lines = log.split('\n')
    if lines and lines[-1] == '':
        lines = lines[:-1]
    if not lines:
        return None, 'log %d is empty' % number
    pins = []
    seen_job = False
    for n, raw in enumerate(lines, 1):
        line = raw[:-1] if raw.endswith('\r') else raw
        parts = line.split('\t', 2)
        if len(parts) != 3:
            return None, 'log %d line %d is not job TAB step TAB text' % (number, n)
        stamp = _STAMP.fullmatch(parts[2])
        if stamp is None:
            return None, 'log %d line %d has no timestamp in the pinned form' % (number, n)
        if parts[0] != JOB:
            continue
        seen_job = True
        message = stamp.group(1)
        if message is not None:
            found = _PIN_MESSAGE.fullmatch(message)
            if found is not None:
                pins.append(found.group(1))
    if not seen_job:
        return None, 'log %d has no line of the job %s' % (number, JOB)
    if not pins:
        return None, 'log %d has no pin line' % number
    return pins, None


def pinned_governor(ci_logs):
    try:
        if type(ci_logs) is not list or not ci_logs or any(type(log) is not str for log in ci_logs):
            return _pin_refused('ci_logs is not a non-empty list of texts')
        values = set()
        for number, log in enumerate(ci_logs, 1):
            pins, why = _log_pins(log, number)
            if why is not None:
                return _pin_refused(why)
            values.update(pins)
        if len(values) != 1:
            return _pin_refused('the pin lines give %d different values' % len(values))
        return {'value': next(iter(values)), 'findings': []}
    except Exception:
        return _pin_refused('an unexpected error')


def _constant(name):
    raise _Reject('constant')


def _pairs(pairs):
    seen = set()
    for key, _ in pairs:
        if key in seen:
            raise _Reject('duplicate')
        seen.add(key)
    return dict(pairs)


def _json_refused(reason, detail):
    return {'value': None, 'findings': [{'reason': reason, 'detail': detail[:_MAX_DETAIL]}]}


def _holds_lone_surrogate(value):
    """Whether a key or a string of plain data, at any depth, cannot be written as UTF-8."""
    stack = [value]
    while stack:
        item = stack.pop()
        if type(item) is dict:
            stack.extend(item.keys())
            stack.extend(item.values())
        elif type(item) is list:
            stack.extend(item)
        elif type(item) is str:
            try:
                item.encode('utf-8')
            except UnicodeEncodeError:
                return True
    return False


def parse_json(text):
    try:
        if type(text) is not str:
            return _json_refused('argument', 'text is not a str')
        if text == '':
            return _json_refused('argument', 'text is empty')
        try:
            text.encode('utf-8')
        except UnicodeEncodeError:
            return _json_refused('argument', 'text cannot be encoded as UTF-8')
        try:
            value = json.loads(text, parse_constant=_constant, object_pairs_hook=_pairs)
        except _Reject as rejected:
            return _json_refused(rejected.reason, 'the text holds a ' + rejected.reason)
        except (ValueError, RecursionError) as exc:
            return _json_refused('json', 'json.loads gave ' + type(exc).__name__)
        problem = evaluation_derive.plain_data_problem(value)
        if problem is not None:
            return _json_refused('plain', problem['detail'])
        if _holds_lone_surrogate(value):
            return _json_refused('plain', 'a key or a string holds a lone surrogate')
        return {'value': value, 'findings': []}
    except Exception:
        return _json_refused('json', 'an unexpected error')
