"""Form checks for the event log of specification 2, sections 6.1 to 6.4 (task TASK-001).

Given the bytes or the text of an event log, ``check_log`` reports, for each line, the parsed event or the list of its
findings, each naming the rule it breaks (a section of specification 2 and a short name, for example ``6.1:seq``).
``check_record``, ``check_payload`` and ``check_decision`` check one record, one payload or one decision contract.

Limits (TASK-001 AC7):
- It checks form only. Its results say "no error found" or list the findings; they never say that a line, a record or
  an event is right, counts as evidence, counts as an approval, or is current.
- It does not check that the ids named in approval_record, decision_record, refers_to or blocked_by exist, and it
  checks reason only as a non-empty string.
- It checks no state transition (specification 1 sections 5 and 6), recomputes no hash, and treats the fencing rule
  of specification 1 section 8 as out of scope beyond the form of the token (AC3).
- Of the acceptance keys of section 6.4 only decision is required (a reading). When present, task_content_hash must
  be 64 lowercase hex digits, evaluated_commit a commit id, next_task_state a state name of section 2, and
  profile_used a list of objects with exactly its four keys (the values inside each item are not checked);
  intent_versions and fact_kind are checked by the record rules (fact_kind must be interpretation). The other
  acceptance keys are not checked.
- A decision.execution payload may hold, besides the record keys, decision and error, the keys of specification 3
  section 9's execution decision record (TASK-011): contract_hash, contract_version, base_commit, head_commit,
  log_seq, delta, checks, outcomes_fired, read_set, signatures, intent_versions, dependencies, constitution, runtime,
  budgets, policy_version, engine_identity, uncovered and state_effect; any other key is an unknown key. None of them
  is required (a reading). When present:
  - base_commit and head_commit must be full lowercase hex commit ids; log_seq an integer at least 0 and not a
    boolean; contract_hash 64 lowercase hex digits; contract_version v followed by digits;
  - engine_identity an object with exactly code_sha256 (null or 64 lowercase hex digits) and python ("X.Y.Z", digits);
  - checks a list of exactly eight objects with exactly the keys check, status, outcome and detail: check the integers
    1 to 8 (not booleans), each once; status one of passed, fired, skipped and not_run; outcome a value of
    EXECUTION_ORDER (an execution decision value other than CONTINUE) when status is fired and null otherwise; detail a
    string;
  - outcomes_fired a list of the fired values of specification 3 section 7 (STOP: violation, STOP: scope invalid,
    STOP: runtime insufficient, ESCALATE, BLOCKED, REPLAN, CONTINUE_WITH; CONTINUE is not one of them), without
    repeats and in that order; when decision is not null, decision must equal its first value, or CONTINUE when it is
    empty; when checks is present and of the form above, outcomes_fired must hold exactly the distinct outcomes of
    its fired checks (specification 3 section 9, revision 7), also when decision is null; a record with only one of
    the two keys is not held to this;
  - policy_version a non-empty string or null;
  - intent_versions, for this payload type only, either in the record form or an object mapping each entry to exactly
    {contract, current}, each a non-empty string or null; any other value is refused (a reading, decision D-337's
    erratum of AC3, carried to the next revision of specifications 2 and 3);
  - of delta, signatures, uncovered and state_effect only that each is a list, and of read_set, dependencies,
    constitution, runtime and budgets only that each is an object, is checked, not the forms inside.
  No Resume Check exists until TASK-008, so no real execution record is checked by this module yet.
- The audit copies of specification 2 revision 4 (TASK-029 AC7): the record keys risk_class and evidence_profile, and
  the form rules of a record whose evidence_type is risk_class or evidence_profile: fact_kind observation; source_class
  deterministic_tool_local or deterministic_tool_external_ci; its own key, whose value is null or, for risk_class, one
  of low, medium, high and critical, or, for evidence_profile, a list of objects with exactly dimension (a non-empty
  string) and evidence_types (a list of non-empty strings); not the other key; commit and intent_versions present; no
  outcome, gate, blocking_kind or dimension. A record of any other evidence_type that carries either key is out of
  form too. These findings all begin "6.2:audit_copy", and a record that carries neither key and neither name gets
  none of them. The values are the writer's statements and are not checked beyond their form.
- The observed read-set record of specification 2 revision 6 (TASK-064 AC1): the record key read_paths (so check_record
  no longer refuses it as an unknown key), and the form rules of a record whose evidence_type is observed_read_set:
  fact_kind observation; source_class deterministic_tool_local; subject "TASK-" followed by digits; read_paths present,
  a list of non-empty strings with no repeat by exact string equality (an empty list is of form); and none of session,
  outcome, gate, blocking_kind, dimension, commit and intent_versions. A record of any other evidence_type, or with
  none, that carries read_paths is out of form too. These findings all begin "6.2:read_set", and a record that carries
  neither read_paths nor the name gets none of them. The paths are the writer's statements: no path form is checked
  (specification 2 section 10 point 13), and how the recorder names the adapter and the session, in words, is not
  checked (a limit).
- The session claims of specification 2 revision 10 (TASK-077 AC2 to AC4): the record keys session, acs and text
  (so check_record no longer refuses them as unknown keys), and their form rules: session, when present, a non-empty
  string, on a record of any fact_kind (a reading); session is set when it is present and a non-empty string; text,
  when present, a non-empty string, allowed only on a record whose fact_kind is claim and whose session is set; acs,
  when present, a non-empty list of distinct non-empty strings, allowed only on a record with gate set or on a claim
  whose session is set, where it holds exactly one id. These findings are "6.2:session", "6.2:text" and "6.2:acs".
  Each value is the writer's statement, recorded and not checked against anything else; no check derives standing
  from these keys' values. The pinned identities of governor.py and resume_check.py do not
  see this module: a change here changes which records are well formed for the governor and the evaluator, and
  neither pin sees it (a limit).
- The CI run key (task TASK-195; specification 2 section 6.2 :151; DEF-0051's first precondition): the record key ci_run
  (so check_record no longer refuses it as an unknown key) and its form rule: when present, a mapping of exactly run_id,
  job_id and step, each a non-empty string that UTF-8 can encode, allowed only on a record whose source_class is
  deterministic_tool_external_ci. The finding is "6.2:ci_run" for any other form and for any other class. The value is the
  writer's statement of the CI step that its record rests on, recorded and not checked here; what the evaluation does with
  it is rule (E) of specification 2 section 10 point 11; a record without it is as well formed as before.
- The scope review record (task TASK-353; specification 2 section 6.2, revision 42): the record key
  held_scope_review and the approval_binding kind scope_review, allowed only together; check_held_scope_review states
  the form, and its findings are "6.2:held_scope_review". It is form only: neither the binding's hash is computed from
  claims nor refers_to from the commit (this module imports no hash function), the commit ids are not looked up in Git,
  nothing says that claims are the claimed commits of the range, the drift.detected that refers_to names is not looked
  for, decision_ref is not looked up, a fencing_token on the line of the record is not refused, and a second record for
  the same commit is refused by no check here (record_id is not checked for repeats). Whoever reads this record must
  check the two hashes itself. TASK-353 adds no code that writes or reads it.
- An Edit's claim (task TASK-096; specification 1 section 12, specification 2 revision 11): text is also allowed on a
  claim whose evidence_type is contract_edit, whose subject is "TASK-" followed by digits and which has no session key
  (_is_edit_claim); the session and acs rules above are unchanged for it, and every other record keeps the text rule
  above. The marker contract_edit is TASK-096's choice, carried to specification 2's next revision.
- An intent's claim (task TASK-098; specification 1 section 12, specification 2 revision 11): text is also allowed on a
  claim whose evidence_type is intent, whose subject is "INT-" followed by digits and which has no session key
  (_is_intent_claim); the session and acs rules are unchanged for it. The marker intent is TASK-098's choice, carried
  to specification 2's next revision with contract_edit.
- record_id is checked as a non-empty string; whether it is unique across a log is not checked. evidence_type and
  dimension are open vocabularies, checked as non-empty strings only.
- An ignored duplicate is reported as such whether or not the line it repeats has findings of its own.
- It reads only what it is given: it opens no file, writes nothing, starts no process and makes no network call.

Readings of the specifications that the contract marks "(reading)" are noted where they are applied.
"""

import collections
import datetime
import json
import re

EVENT_TYPES = frozenset({
    'task.drafted', 'task.approved', 'task.blocked', 'task.unblocked', 'task.submitted', 'decision.acceptance',
    'decision.execution', 'task.done', 'task.stale', 'task.replanned', 'intent.changed', 'drift.detected',
    'violation.detected', 'evidence.stale', 'conflict.detected', 'record.added'})
STATE_NAMES = frozenset({
    'DRAFT', 'READY', 'IN_PROGRESS', 'VERIFYING', 'ACCEPTED', 'DONE', 'IN_REVIEW', 'REWORK', 'ESCALATED', 'REJECTED',
    'BLOCKED', 'STALE'})
ENVELOPE_REQUIRED = ('event_id', 'type', 'appended_at', 'seq', 'payload')
ENVELOPE_KEYS = frozenset(ENVELOPE_REQUIRED + ('task_id', 'fencing_token', 'corrects'))
FACT_KINDS = frozenset({'claim', 'observation', 'interpretation', 'authority'})
SOURCE_CLASSES = frozenset({
    'agent_declared', 'same_lineage_review', 'deterministic_tool_local', 'deterministic_tool_external_ci',
    'cross_vendor_review', 'decision_agent', 'human_authority', 'delegate_ai'})
OUTCOMES = frozenset({'pass', 'fail', 'blocking'})
BLOCKING_KINDS = frozenset({'out_of_scope', 'forbidden_path', 'violation', 'constitution', 'other'})
BINDING_KINDS = frozenset({'contract', 'acceptance', 'change_request', 'baseline', 'scope_review'})
RECORD_REQUIRED = ('record_id', 'fact_kind', 'source_class', 'recorder', 'subject')
RECORD_KEYS = frozenset(RECORD_REQUIRED + (
    'evidence_type', 'dimension', 'gate', 'outcome', 'blocking_kind', 'commit', 'intent_versions', 'approval_binding',
    'decision_ref', 'models', 'basis', 'stands_for', 'refers_to', 'risk_class', 'evidence_profile', 'read_paths',
    'session', 'acs', 'text', 'ci_run', 'ci_fetch', 'held_decision', 'held_acceptance', 'deferred_item',
    'held_scope_review'))
CI_RUN_KEYS = frozenset({'run_id', 'job_id', 'step'})
CI_RUN_SOURCE = 'deterministic_tool_external_ci'
# The audit copies of specification 2 revision 4 (TASK-029 AC7).
AUDIT_COPY_TYPES = ('risk_class', 'evidence_profile')
AUDIT_COPY_SOURCES = frozenset({'deterministic_tool_local', 'deterministic_tool_external_ci'})
AUDIT_COPY_FORBIDDEN = ('outcome', 'gate', 'blocking_kind', 'dimension')
RISK_CLASSES = frozenset({'low', 'medium', 'high', 'critical'})
# The observed read-set record of specification 2 revision 6 (TASK-064 AC1).
READ_SET_TYPE = 'observed_read_set'
READ_SET_FORBIDDEN = ('session', 'outcome', 'gate', 'blocking_kind', 'dimension', 'commit', 'intent_versions')
ACCEPTANCE_DECISIONS = frozenset({'ACCEPT', 'NEEDS_REVIEW', 'INSUFFICIENT_EVIDENCE', 'NEEDS_REWORK', 'REJECT'})
EXECUTION_DECISIONS = frozenset({
    'CONTINUE', 'CONTINUE_WITH', 'REPLAN', 'STOP: scope invalid', 'STOP: runtime insufficient', 'STOP: violation',
    'BLOCKED', 'ESCALATE'})
ACCEPTANCE_KEYS = frozenset({
    'task_content_hash', 'evaluated_commit', 'intent_versions', 'next_task_state', 'table_row', 'profile_used',
    'missing_gates', 'blocking', 'failed_gates', 'reverify', 'approval_record', 'policy_version', 'level_version',
    'governor_identity', 'ruleset_version', 'scenario_set_hash', 'uncovered', 'rests_on_ai', 'ci_read_in_run'})
PROFILE_KEYS = frozenset({'dimension', 'required', 'satisfied_by', 'missing_types'})
# The keys of specification 3 section 9's execution decision record besides the record keys, decision and error
# (TASK-011 AC1), and the order of section 7 in which fired outcomes are listed (TASK-011 AC2).
EXECUTION_KEYS = frozenset({
    'contract_hash', 'contract_version', 'base_commit', 'head_commit', 'log_seq', 'delta', 'checks',
    'outcomes_fired', 'read_set', 'signatures', 'intent_versions', 'dependencies', 'constitution', 'runtime',
    'budgets', 'policy_version', 'engine_identity', 'uncovered', 'state_effect'})
EXECUTION_ORDER = ('STOP: violation', 'STOP: scope invalid', 'STOP: runtime insufficient', 'ESCALATE', 'BLOCKED',
                   'REPLAN', 'CONTINUE_WITH')
CHECK_KEYS = frozenset({'check', 'status', 'outcome', 'detail'})
CHECK_STATUSES = frozenset({'passed', 'fired', 'skipped', 'not_run'})
RECORD_PAYLOAD_TYPES = frozenset({'record.added', 'violation.detected', 'decision.acceptance', 'decision.execution'})
DECISION_TYPES = frozenset({'decision.acceptance', 'decision.execution'})

_TIME = re.compile(r'([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})(\.[0-9]+)?Z')
_HASH = re.compile(r'[0-9a-f]{64}')
_COMMIT = re.compile(r'[0-9a-f]{40}|[0-9a-f]{64}')
_VERSION = re.compile(r'v[0-9]+')
_TASK = re.compile(r'TASK-[0-9]+')
_CHANGE = re.compile(r'CHG-[0-9]+')
_GATE = re.compile(r'G[0-9]+')
_BOM = b'\xef\xbb\xbf'


class Finding(collections.namedtuple('Finding', ('rule', 'detail'))):
    """One broken rule: ``rule`` names it (section and short name), ``detail`` says where and how."""

    __slots__ = ()

    def __str__(self):
        return '%s: %s' % (self.rule, self.detail)


class LineReport:
    """The result for one line: its number, the parsed event (only when no finding was made), its findings, and the
    number of the earlier line it repeats when it is an ignored duplicate (specification 1 section 7 point 4)."""

    __slots__ = ('number', 'event', 'findings', 'duplicate_of')

    def __init__(self, number, event, findings, duplicate_of=None):
        self.number = number
        self.findings = tuple(findings)
        self.event = None if self.findings else event
        self.duplicate_of = duplicate_of

    def describe(self):
        head = 'line %d' % self.number
        if self.duplicate_of is not None:
            head += ' (an ignored duplicate of line %d)' % self.duplicate_of
        if not self.findings:
            return head + ': no error found'
        return head + ': ' + '; '.join(str(f) for f in self.findings)


class LogReport:
    """The result for a whole log: the findings about the text as a whole, and one LineReport per line."""

    __slots__ = ('text_findings', 'lines')

    def __init__(self, text_findings, lines):
        self.text_findings = tuple(text_findings)
        self.lines = tuple(lines)

    def findings(self):
        """Every finding, as (line number, finding); line number 0 for a finding about the text as a whole."""
        out = [(0, f) for f in self.text_findings]
        for line in self.lines:
            out.extend((line.number, f) for f in line.findings)
        return out

    def describe(self):
        parts = ['text: ' + '; '.join(str(f) for f in self.text_findings)] if self.text_findings else []
        parts.extend(line.describe() for line in self.lines)
        if not self.findings():
            parts.append('no error found')
        return '\n'.join(parts)


class _Malformed(ValueError):
    pass


def _pairs(pairs):
    """object_pairs_hook: a repeated key in one JSON object makes the object ambiguous (reading: not one object)."""
    out = {}
    for key, value in pairs:
        if key in out:
            raise _Malformed('repeated key %r' % key)
        out[key] = value
    return out


def _constant(name):
    """parse_constant: NaN and the infinities are not JSON."""
    raise _Malformed('%s is not a JSON value' % name)


def _is_str(value):
    return isinstance(value, str) and value != ''


def _is_int(value, minimum=None):
    return isinstance(value, int) and not isinstance(value, bool) and (minimum is None or value >= minimum)


def _matches(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def _in(values, value):
    return isinstance(value, str) and value in values


def _is_str_list(value):
    return isinstance(value, list) and all(_is_str(item) for item in value)


def _is_time(value):
    """A UTC time of section 6.1 that exists on the calendar (reading: a leap second, :60, is refused)."""
    if not isinstance(value, str):
        return False
    m = _TIME.fullmatch(value)
    if m is None:
        return False
    try:
        datetime.datetime(*(int(g) for g in m.groups()[:6]))
    except ValueError:
        return False
    return True


# The form of each payload key of section 6.3 (AC5), as (test, description).
_VERSION_FORM = (lambda v: _matches(_VERSION, v), 'v followed by digits')
_HASH_FORM = (lambda v: _matches(_HASH, v), '64 lowercase hex digits')
_STR_FORM = (_is_str, 'a non-empty string')
_LIST_FORM = (_is_str_list, 'a list of non-empty strings (reading: section 6.3 says lists of strings)')
_COMMIT_FORM = (lambda v: _matches(_COMMIT, v), 'a full lowercase hex commit id')
_BOOL_FORM = (lambda v: isinstance(v, bool), 'true or false')


def _one_of(*values):
    return (lambda v: _in(frozenset(values), v), 'one of ' + ', '.join(values))


PAYLOAD_FORMS = {
    'task.drafted': {'contract_version': _VERSION_FORM, 'contract_hash': _HASH_FORM},
    'task.approved': {'contract_version': _VERSION_FORM, 'contract_hash': _HASH_FORM, 'approval_record': _STR_FORM},
    'task.blocked': {'reason': _STR_FORM, 'blocked_by': _LIST_FORM},
    'task.unblocked': {'reason': _STR_FORM},
    'task.submitted': {'commit': _COMMIT_FORM, 'compensating': _BOOL_FORM},
    'task.done': {'decision_record': _STR_FORM},
    'task.stale': {'cause': _one_of('intent_change', 'conflict'), 'refers_to': _STR_FORM},
    'task.replanned': {'contract_version': _VERSION_FORM, 'contract_hash': _HASH_FORM},
    'intent.changed': {'entity': _STR_FORM, 'from_version': _VERSION_FORM, 'to_version': _VERSION_FORM,
                       'change_request': (lambda v: _matches(_CHANGE, v), 'CHG- followed by digits')},
    'drift.detected': {'paths': _LIST_FORM, 'entities': _LIST_FORM},
    'evidence.stale': {'records': _LIST_FORM, 'reason': _one_of('commit', 'intent_version')},
}


def _keys_and_forms(obj, forms, rule, where):
    """Exactly the keys of ``forms``, each of its form."""
    findings = []
    for key in sorted(k for k in obj if k not in forms):
        findings.append(Finding(rule + ':unknown_key', '%s has the key %r, which section 6.3 does not name' % (where, key)))
    for key in sorted(forms):
        if key not in obj:
            findings.append(Finding(rule + ':missing_key', '%s lacks %r' % (where, key)))
            continue
        test, text = forms[key]
        if not test(obj[key]):
            findings.append(Finding(rule + ':' + key, '%s %r is not %s' % (where, key, text)))
    return findings


def check_record(record, extra_keys=frozenset(), where='record', section='6.2'):
    """The form of one record of section 6.2 (AC4). ``extra_keys`` are further keys the caller allows, and ``section``
    names the section(s) whose keys are allowed, for the unknown-key finding (``6.4`` for a decision contract)."""
    if not isinstance(record, dict):
        return [Finding('6.2:record', '%s is not a JSON object' % where)]
    findings = []
    names = 'section 6.2 does not name' if section == '6.2' else 'sections 6.2 and %s do not name' % section
    for key in sorted(k for k in record if k not in RECORD_KEYS and k not in extra_keys):
        findings.append(Finding(section + ':unknown_key', '%s has the key %r, which %s' % (where, key, names)))
    for key in RECORD_REQUIRED:
        if key not in record:
            findings.append(Finding('6.2:missing_key', '%s lacks %r (reading: required)' % (where, key)))
    for key in ('record_id', 'recorder', 'subject'):
        if key in record and not _is_str(record[key]):
            findings.append(Finding('6.2:' + key, '%s %r is not a non-empty string' % (where, key)))
    if 'fact_kind' in record and not _in(FACT_KINDS, record['fact_kind']):
        findings.append(Finding('6.2:fact_kind', '%s fact_kind is not claim, observation, interpretation or authority' % where))
    if 'source_class' in record and not _in(SOURCE_CLASSES, record['source_class']):
        findings.append(Finding('6.2:source_class', '%s source_class is not one of the classes of DM B3' % where))
    findings.extend(_check_outcome(record, where))
    if 'commit' in record and not _matches(_COMMIT, record['commit']):
        findings.append(Finding('6.2:commit', '%s commit is not a full lowercase hex commit id' % where))
    if 'intent_versions' in record and not _is_intent_versions(record['intent_versions']):
        findings.append(Finding('6.2:intent_versions', '%s intent_versions does not map ids to versions v<digits>' % where))
    findings.extend(_check_binding(record, where))
    findings.extend(_check_review_fields(record, where))
    if 'gate' in record and not _matches(_GATE, record['gate']):
        findings.append(Finding('6.2:gate', '%s gate is not G followed by digits' % where))
    for key in ('evidence_type', 'dimension', 'refers_to'):
        if key in record and not _is_str(record[key]):
            findings.append(Finding('6.2:' + key, '%s %r is not a non-empty string' % (where, key)))
    findings.extend(check_audit_copy(record, where))
    findings.extend(check_read_set(record, where))
    findings.extend(check_session_claim(record, where))
    findings.extend(check_ci_run(record, where) + check_ci_fetch(record, where) + check_held_decision(record, where) + check_held_acceptance(record, where))
    findings.extend(check_deferred_item(record, where) + check_held_scope_review(record, where))
    return findings


def _is_ci_run_text(value):
    if not _is_str(value):
        return False
    try:
        value.encode('utf-8')
    except UnicodeEncodeError:
        return False
    return True


def check_ci_run(record, where='record'):
    """The ci_run rule of specification 2 section 6.2 (TASK-195), for one record (a dict): when the key is present its value
    is a mapping of exactly run_id, job_id and step, each a non-empty text that UTF-8 can encode, and the record's
    source_class is deterministic_tool_external_ci. Every finding is "6.2:ci_run"; a record without the key gets none."""
    if 'ci_run' not in record:
        return []
    findings = []
    value = record['ci_run']
    if not isinstance(value, dict) or set(value) != CI_RUN_KEYS or not all(_is_ci_run_text(v) for v in value.values()):
        findings.append(Finding('6.2:ci_run', '%s ci_run is not a mapping of exactly run_id, job_id and step, each a '
                                'non-empty text' % where))
    if record.get('source_class') != CI_RUN_SOURCE:
        findings.append(Finding('6.2:ci_run', '%s carries ci_run, but its source_class is not %s' % (where, CI_RUN_SOURCE)))
    return findings


def _is_audit_value(kind, value):
    if value is None:
        return True
    if kind == 'risk_class':
        return _in(RISK_CLASSES, value)
    return isinstance(value, list) and all(
        isinstance(e, dict) and set(e) == {'dimension', 'evidence_types'} and _is_str(e['dimension'])
        and _is_str_list(e['evidence_types']) for e in value)


def check_audit_copy(record, where='record'):
    """The audit-copy rules of specification 2 revision 4 (TASK-029 AC7), for one record (a dict). Every finding's rule
    begins "6.2:audit_copy"; a record that carries neither key and neither evidence_type name gets none."""
    findings = []
    kind = record.get('evidence_type')
    if not _in(frozenset(AUDIT_COPY_TYPES), kind):
        for key in AUDIT_COPY_TYPES:
            if key in record:
                findings.append(Finding('6.2:audit_copy_key', '%s carries %r, but its evidence_type is not %r'
                                        % (where, key, key)))
        return findings
    other = AUDIT_COPY_TYPES[1] if kind == AUDIT_COPY_TYPES[0] else AUDIT_COPY_TYPES[0]
    if record.get('fact_kind') != 'observation':
        findings.append(Finding('6.2:audit_copy_fact_kind', '%s is an audit copy whose fact_kind is not observation' % where))
    if not _in(AUDIT_COPY_SOURCES, record.get('source_class')):
        findings.append(Finding('6.2:audit_copy_source_class', '%s is an audit copy whose source_class is neither '
                                'deterministic_tool_local nor deterministic_tool_external_ci' % where))
    if kind not in record:
        findings.append(Finding('6.2:audit_copy_key', '%s is a %s audit copy that lacks its key %r' % (where, kind, kind)))
    elif not _is_audit_value(kind, record[kind]):
        findings.append(Finding('6.2:audit_copy_value', '%s %r is not null or a value of its form' % (where, kind)))
    if other in record:
        findings.append(Finding('6.2:audit_copy_key', '%s is a %s audit copy that carries %r' % (where, kind, other)))
    for key in ('commit', 'intent_versions'):
        if key not in record:
            findings.append(Finding('6.2:audit_copy_binding', '%s is an audit copy that lacks %r' % (where, key)))
    for key in AUDIT_COPY_FORBIDDEN:
        if key in record:
            findings.append(Finding('6.2:audit_copy_forbidden', '%s is an audit copy that carries %r' % (where, key)))
    return findings


def _is_read_paths(value):
    if not isinstance(value, list) or not all(_is_str(p) for p in value):
        return False
    return len(set(value)) == len(value)


def check_read_set(record, where='record'):
    """The observed read-set rules of specification 2 revision 6 (TASK-064 AC1), for one record (a dict). Every
    finding's rule begins "6.2:read_set"; a record that carries neither read_paths nor the name gets none."""
    findings = []
    if record.get('evidence_type') != READ_SET_TYPE:
        if 'read_paths' in record:
            findings.append(Finding('6.2:read_set_key', '%s carries %r, but its evidence_type is not %r'
                                    % (where, 'read_paths', READ_SET_TYPE)))
        return findings
    if record.get('fact_kind') != 'observation':
        findings.append(Finding('6.2:read_set_fact_kind', '%s is an observed read-set record whose fact_kind is not '
                                'observation' % where))
    if record.get('source_class') != 'deterministic_tool_local':
        findings.append(Finding('6.2:read_set_source_class', '%s is an observed read-set record whose source_class is '
                                'not deterministic_tool_local' % where))
    if not _matches(_TASK, record.get('subject')):
        findings.append(Finding('6.2:read_set_subject', '%s is an observed read-set record whose subject is not '
                                '"TASK-" followed by digits' % where))
    if 'read_paths' not in record:
        findings.append(Finding('6.2:read_set_key', '%s is an observed read-set record that lacks %r'
                                % (where, 'read_paths')))
    elif not _is_read_paths(record['read_paths']):
        findings.append(Finding('6.2:read_set_value', '%s read_paths is not a list of distinct non-empty strings'
                                % where))
    for key in READ_SET_FORBIDDEN:
        if key in record:
            findings.append(Finding('6.2:read_set_forbidden', '%s is an observed read-set record that carries %r'
                                    % (where, key)))
    return findings


def _is_edit_claim(record):
    """TASK-096: an Edit's claim, which may carry text with no session: fact_kind claim, evidence_type contract_edit,
    subject "TASK-" followed by digits, and no session key."""
    return (record.get('fact_kind') == 'claim' and record.get('evidence_type') == 'contract_edit'
            and _matches(_TASK, record.get('subject')) and 'session' not in record)


_INTENT = re.compile(r'INT-[0-9]+')


def _is_intent_claim(record):
    """TASK-098: an intent's claim, which may carry text with no session: fact_kind claim, evidence_type intent,
    subject "INT-" followed by digits, and no session key."""
    return (record.get('fact_kind') == 'claim' and record.get('evidence_type') == 'intent'
            and _matches(_INTENT, record.get('subject')) and 'session' not in record)


def check_session_claim(record, where='record'):
    """The rules of the keys session, text and acs of specification 2 revision 10 (TASK-077 AC2 to AC4), for one
    record (a dict). The findings are "6.2:session", "6.2:text" and "6.2:acs"; a record that carries none of the three
    keys gets none."""
    findings = []
    if 'session' in record and not _is_str(record['session']):
        findings.append(Finding('6.2:session', '%s session is not a non-empty string' % where))
    session_claim = record.get('fact_kind') == 'claim' and _is_str(record.get('session'))
    if 'text' in record:
        if not _is_str(record['text']):
            findings.append(Finding('6.2:text', '%s text is not a non-empty string' % where))
        elif not (session_claim or _is_edit_claim(record) or _is_intent_claim(record)):
            findings.append(Finding('6.2:text', '%s carries text, but it is not a claim whose session is set' % where))
    if 'acs' in record:
        acs = record['acs']
        if not _is_read_paths(acs) or not acs:
            findings.append(Finding('6.2:acs', '%s acs is not a non-empty list of distinct non-empty strings' % where))
        elif session_claim:
            if len(acs) != 1:
                findings.append(Finding('6.2:acs', '%s is a claim whose session is set, and its acs does not hold '
                                        'exactly one id' % where))
        elif 'gate' not in record:
            findings.append(Finding('6.2:acs', '%s carries acs, but it has no gate and is not a claim whose session is '
                                    'set' % where))
    return findings


def _check_outcome(record, where):
    findings = []
    outcome = record.get('outcome')
    if 'outcome' in record and not _in(OUTCOMES, outcome):
        findings.append(Finding('6.2:outcome', '%s outcome is not pass, fail or blocking' % where))
    if outcome == 'blocking' and 'blocking_kind' not in record:
        findings.append(Finding('6.2:blocking_kind', '%s has outcome blocking but no blocking_kind' % where))
    if outcome != 'blocking' and 'blocking_kind' in record:
        findings.append(Finding('6.2:blocking_kind', '%s has blocking_kind without outcome blocking' % where))
    if 'blocking_kind' in record and not _in(BLOCKING_KINDS, record['blocking_kind']):
        findings.append(Finding('6.2:blocking_kind', '%s blocking_kind is not one of %s' % (where, ', '.join(sorted(BLOCKING_KINDS)))))
    return findings


def _is_intent_versions(value):
    return isinstance(value, dict) and all(_is_str(k) and _matches(_VERSION, v) for k, v in value.items())


def _check_binding(record, where):
    if 'approval_binding' not in record:
        if record.get('fact_kind') == 'authority':
            return [Finding('6.2:approval_binding', '%s is an authority record without approval_binding' % where)]
        return []
    b = record['approval_binding']
    if not (isinstance(b, dict) and set(b) == {'kind', 'hash'} and _in(BINDING_KINDS, b['kind'])
            and _matches(_HASH, b['hash'])):
        return [Finding('6.2:approval_binding', '%s approval_binding is not {kind, hash} with kind contract, acceptance, '
                        'change_request, baseline or scope_review and a 64-hex hash' % where)]
    return []


def _check_review_fields(record, where):
    findings = []
    kind = record.get('evidence_type')
    needs_ref = record.get('source_class') == 'decision_agent' or kind == 'other_model_review'
    if needs_ref and 'decision_ref' not in record:
        findings.append(Finding('6.2:decision_ref', '%s needs decision_ref (a decision_agent record or an other_model_review)' % where))
    if 'decision_ref' in record and not _is_str(record['decision_ref']):
        findings.append(Finding('6.2:decision_ref', '%s decision_ref is not a non-empty string' % where))
    if kind == 'other_model_review' and 'models' not in record:
        findings.append(Finding('6.2:models', '%s is an other_model_review without models' % where))
    if 'models' in record:
        m = record['models']
        if not (isinstance(m, dict) and set(m) == {'reviewer', 'implementer'} and _is_str(m['reviewer'])
                and _is_str(m['implementer'])):
            findings.append(Finding('6.2:models', '%s models is not {reviewer, implementer} with non-empty strings' % where))
    if kind == 'decision_agent_review':
        for key in ('basis', 'stands_for'):
            if key not in record:
                findings.append(Finding('6.2:' + key, '%s is a decision_agent_review without %s' % (where, key)))
    if 'basis' in record and not (_is_str(record['basis']) or (_is_str_list(record['basis']) and record['basis'])):
        findings.append(Finding('6.2:basis', '%s basis is not a non-empty string or list of strings (reading)' % where))
    if 'stands_for' in record and not _is_str(record['stands_for']):
        findings.append(Finding('6.2:stands_for', '%s stands_for is not a non-empty string' % where))
    return findings


def check_decision(event_type, payload, where='payload'):
    """The decision contract of section 6.4 (AC6), the payload of decision.acceptance and decision.execution."""
    if event_type not in DECISION_TYPES:
        return [Finding('6.4:type', '%r is not decision.acceptance or decision.execution' % (event_type,))]
    acceptance = event_type == 'decision.acceptance'
    extra = frozenset({'decision', 'error'}) | (ACCEPTANCE_KEYS if acceptance else EXECUTION_KEYS)
    viewed = payload
    if not acceptance and isinstance(payload, dict) and 'intent_versions' in payload:
        # TASK-011 AC3 (reading; decision D-337's erratum): for this payload type intent_versions may have section 9's
        # form or the record form, both checked below, so the record rules see the payload without it.
        viewed = {k: v for k, v in payload.items() if k != 'intent_versions'}
    findings = check_record(viewed, extra, where, '6.4')
    if not isinstance(payload, dict):
        return findings
    if not acceptance:
        findings.extend(_check_execution_keys(payload, where))
    if 'decision' not in payload:
        findings.append(Finding('6.4:decision', '%s lacks decision' % where))
        return findings
    decision = payload['decision']
    has_error = 'error' in payload
    if (decision is None) != has_error:
        findings.append(Finding('6.4:error', '%s decision must be null exactly when error is present' % where))
    if has_error and not _is_str(payload['error']):
        findings.append(Finding('6.4:error', '%s error is not a non-empty string (reading)' % where))
    allowed = ACCEPTANCE_DECISIONS if acceptance else EXECUTION_DECISIONS
    if decision is not None and not _in(allowed, decision):
        findings.append(Finding('6.4:decision', '%s decision %r is not one of the %d %s values' % (
            where, decision, len(allowed), 'acceptance' if acceptance else 'execution')))
    if 'subject' in payload and _is_str(payload['subject']) and not _matches(_TASK, payload['subject']):
        findings.append(Finding('6.4:subject', '%s subject is not a task id (reading: TASK- followed by digits)' % where))
    if acceptance:
        # Of the acceptance keys only decision is required (reading: section 6.4 does not say which keys a result
        # with an error carries); those below are checked for form when they are present.
        if 'task_content_hash' in payload and not _matches(_HASH, payload['task_content_hash']):
            findings.append(Finding('6.4:task_content_hash', '%s task_content_hash is not 64 lowercase hex digits' % where))
        if 'evaluated_commit' in payload and not _matches(_COMMIT, payload['evaluated_commit']):
            findings.append(Finding('6.4:evaluated_commit', '%s evaluated_commit is not a full lowercase hex commit id' % where))
        if 'fact_kind' in payload and payload['fact_kind'] != 'interpretation':
            findings.append(Finding('6.4:fact_kind', '%s fact_kind is not interpretation' % where))
        if 'next_task_state' in payload and not _in(STATE_NAMES, payload['next_task_state']):
            findings.append(Finding('6.4:next_task_state', '%s next_task_state is not a state name of section 2' % where))
        if 'ci_read_in_run' in payload and not _is_ids(payload['ci_read_in_run']):
            findings.append(Finding('6.4:ci_read_in_run', '%s ci_read_in_run is not a list of non-empty strings' % where))
        if 'profile_used' in payload and not _is_profile(payload['profile_used']):
            findings.append(Finding('6.4:profile_used', '%s profile_used is not a list of objects with exactly '
                                    'dimension, required, satisfied_by and missing_types' % where))
    return findings


def _is_ids(value):
    return isinstance(value, list) and all(_is_str(item) for item in value)


def _is_profile(value):
    return isinstance(value, list) and all(isinstance(item, dict) and set(item) == PROFILE_KEYS for item in value)


_PYTHON = re.compile(r'[0-9]+\.[0-9]+\.[0-9]+')
# TASK-011 AC2: the keys checked by JSON type only.
_EXECUTION_LISTS = ('delta', 'signatures', 'uncovered', 'state_effect')
_EXECUTION_OBJECTS = ('read_set', 'dependencies', 'constitution', 'runtime', 'budgets')


def _is_checks(value):
    """Eight objects with exactly check, status, outcome and detail; check 1 to 8 each once; outcome a value of
    EXECUTION_ORDER (never CONTINUE) exactly when status is fired, else null; detail a string (TASK-011 AC2,
    TASK-176 AC1)."""
    if not (isinstance(value, list) and len(value) == 8):
        return False
    seen = []
    for item in value:
        if not (isinstance(item, dict) and set(item) == CHECK_KEYS):
            return False
        if not _is_int(item['check'], 1) or item['check'] > 8 or not _in(CHECK_STATUSES, item['status']):
            return False
        if item['status'] == 'fired':
            if not _in(frozenset(EXECUTION_ORDER), item['outcome']):
                return False
        elif item['outcome'] is not None:
            return False
        if not isinstance(item['detail'], str):
            return False
        seen.append(item['check'])
    return sorted(seen) == list(range(1, 9))


def _check_execution_keys(payload, where):
    """The forms of specification 3 section 9's keys in a decision.execution payload, each checked only when present
    (TASK-011 AC2, AC3)."""
    findings = []

    def bad(key, text):
        findings.append(Finding('6.4:' + key, '%s %s is not %s' % (where, key, text)))

    for key in ('base_commit', 'head_commit'):
        if key in payload and not _matches(_COMMIT, payload[key]):
            bad(key, 'a full lowercase hex commit id')
    if 'log_seq' in payload and not _is_int(payload['log_seq'], 0):
        bad('log_seq', 'an integer at least 0')
    if 'contract_hash' in payload and not _matches(_HASH, payload['contract_hash']):
        bad('contract_hash', '64 lowercase hex digits')
    if 'contract_version' in payload and not _matches(_VERSION, payload['contract_version']):
        bad('contract_version', 'v followed by digits')
    if 'engine_identity' in payload:
        ident = payload['engine_identity']
        if not (isinstance(ident, dict) and set(ident) == {'code_sha256', 'python'}
                and (ident['code_sha256'] is None or _matches(_HASH, ident['code_sha256']))
                and _matches(_PYTHON, ident['python'])):
            bad('engine_identity', 'an object with exactly code_sha256 (null or 64 lowercase hex digits) and python '
                '(X.Y.Z)')
    if 'checks' in payload and not _is_checks(payload['checks']):
        bad('checks', 'eight objects with exactly check (1 to 8, each once), status, outcome and detail')
    if 'outcomes_fired' in payload:
        fired = payload['outcomes_fired']
        if not (isinstance(fired, list) and all(_in(frozenset(EXECUTION_ORDER), v) for v in fired)
                and len(set(fired)) == len(fired)
                and fired == sorted(fired, key=EXECUTION_ORDER.index)):
            bad('outcomes_fired', 'a list of fired execution values without repeats in the order of section 7')
        elif payload.get('decision') is not None and payload.get('decision') != (fired[0] if fired else 'CONTINUE'):
            bad('outcomes_fired', 'a list whose first value is the decision (CONTINUE when it is empty)')
        elif 'checks' in payload and _is_checks(payload['checks']) and set(fired) != {
                item['outcome'] for item in payload['checks'] if item['status'] == 'fired'}:
            bad('outcomes_fired', 'the list of the distinct outcomes of the fired checks')
    if 'policy_version' in payload and not (payload['policy_version'] is None or _is_str(payload['policy_version'])):
        bad('policy_version', 'a non-empty string or null')
    if 'intent_versions' in payload:
        iv = payload['intent_versions']
        if not (_is_intent_versions(iv) or (isinstance(iv, dict) and all(
                _is_str(k) and isinstance(v, dict) and set(v) == {'contract', 'current'}
                and all(x is None or _is_str(x) for x in v.values()) for k, v in iv.items()))):
            bad('intent_versions', 'in the record form or an object mapping each entry to exactly {contract, current} '
                '(reading)')
    for key in _EXECUTION_LISTS:
        if key in payload and not isinstance(payload[key], list):
            bad(key, 'a list')
    for key in _EXECUTION_OBJECTS:
        if key in payload and not isinstance(payload[key], dict):
            bad(key, 'an object')
    return findings


def check_payload(event_type, payload, where='payload'):
    """The payload of one event type of section 6.3 (AC5); records and decisions by AC4 and AC6."""
    if event_type not in EVENT_TYPES:
        return [Finding('6.3:type', '%r is not an event type of section 6.3' % (event_type,))]
    if not isinstance(payload, dict):
        return [Finding('6.1:payload', '%s is not a JSON object' % where)]
    if event_type in DECISION_TYPES:
        return check_decision(event_type, payload, where)
    if event_type == 'record.added':
        return check_record(payload, where=where)
    if event_type == 'violation.detected':
        findings = check_record(payload, where=where)
        for key, want in (('fact_kind', 'observation'), ('outcome', 'blocking'), ('blocking_kind', 'violation')):
            if payload.get(key) != want:
                findings.append(Finding('6.3:violation', '%s %s is not %s' % (where, key, want)))
        return findings
    if event_type == 'conflict.detected':
        forms = {'tasks': _LIST_FORM}
        for key in ('paths', 'interfaces'):
            if key in payload:
                forms[key] = _LIST_FORM
        findings = _keys_and_forms(payload, forms, '6.3', where)
        if 'paths' not in payload and 'interfaces' not in payload:
            findings.append(Finding('6.3:missing_key', '%s has neither paths nor interfaces' % where))
        return findings
    if event_type == 'task.submitted' and 'requested_model' in payload:
        # the launcher's capture submission only (specification 2 section 6.3, revision 21; task TASK-205)
        findings = _keys_and_forms(payload, dict(PAYLOAD_FORMS[event_type], requested_model=_STR_FORM), '6.3', where)
        if payload.get('compensating') is True:
            findings.append(Finding('6.3:requested_model', '%s is compensating and carries requested_model' % where))
        return findings
    return _keys_and_forms(payload, PAYLOAD_FORMS[event_type], '6.3', where)


def _check_fence(obj, event_type):
    if 'fencing_token' not in obj:
        if event_type == 'task.submitted':
            return [Finding('6.1:fencing_token', 'task.submitted lacks fencing_token')]
        return []
    t = obj['fencing_token']
    ok = (isinstance(t, dict) and set(t) == {'epoch', 'counter'} and _is_int(t['counter'], 0)
          and (_is_str(t['epoch']) or _is_int(t['epoch'], 0)))
    if not ok:
        return [Finding('6.1:fencing_token', 'fencing_token is not {epoch, counter} with counter an integer of 0 or '
                        'more and epoch a non-empty string or an integer of 0 or more (reading)')]
    return []


def _check_task_id(obj, event_type, payload):
    findings = []
    has = 'task_id' in obj
    task_id = obj.get('task_id')
    if has and not _matches(_TASK, task_id):
        findings.append(Finding('6.1:task_id', 'task_id is not TASK- followed by digits (reading)'))
    subject = payload.get('subject') if event_type in RECORD_PAYLOAD_TYPES and isinstance(payload, dict) else None
    subject_is_task = _matches(_TASK, subject)
    needed = event_type.startswith(('task.', 'decision.')) or subject_is_task
    if needed and not has:
        findings.append(Finding('6.1:task_id', '%s lacks task_id' % event_type))
    if has and subject_is_task and task_id != subject:
        findings.append(Finding('6.1:task_id', 'task_id differs from the record subject %r' % subject))
    if (has and event_type in ('record.added', 'violation.detected') and _is_str(subject) and not subject_is_task):
        findings.append(Finding('6.1:task_id', 'a record about an intent entity carries task_id (reading)'))
    return findings


class _LogState:
    """What the lines before the current one fixed: the last seq read, and the first line of each event_id."""

    def __init__(self):
        self.previous_seq = None
        self.first_line = {}


def _without_order(obj):
    """The line's object without seq and appended_at, as canonical JSON text, so that true, 1 and 1.0 stay apart when
    two lines are compared; None when the object cannot be written back as text (too deep or too large a number)."""
    try:
        return json.dumps({k: v for k, v in obj.items() if k not in ('seq', 'appended_at')}, sort_keys=True)
    except (ValueError, RecursionError):
        return None


def _int_text(n):
    """An integer as text for a finding, without converting a very large one, whose decimal text may be refused."""
    return '%d' % n if n.bit_length() <= 64 else 'an integer of %d bits' % n.bit_length()


def _check_seq(obj, number, state):
    seq = obj.get('seq')
    expected = number if state.previous_seq is None else state.previous_seq + 1
    state.previous_seq = seq if _is_int(seq) else None
    if 'seq' not in obj:
        return []
    if not _is_int(seq):
        return [Finding('6.1:seq', 'seq is not an integer')]
    if seq != expected:
        return [Finding('6.1:seq', 'seq is %s; expected %s' % (_int_text(seq), _int_text(expected)))]
    return []


def _check_line(number, raw, state):
    try:
        text = raw.decode('utf-8')
    except UnicodeDecodeError as exc:
        state.previous_seq = None
        return LineReport(number, None, [Finding('6.1:utf8', 'the line is not UTF-8 (%s)' % exc.reason)])
    try:
        obj = json.loads(text, object_pairs_hook=_pairs, parse_constant=_constant)
    except (ValueError, RecursionError) as exc:
        state.previous_seq = None
        return LineReport(number, None, [Finding('6.1:json', 'the line is not one JSON object (%s)' % exc)])
    if not isinstance(obj, dict):
        state.previous_seq = None
        return LineReport(number, None, [Finding('6.1:json', 'the line is a JSON %s, not an object' % type(obj).__name__)])
    findings = []
    for key in ENVELOPE_REQUIRED:
        if key not in obj:
            findings.append(Finding('6.1:missing_key', 'the line lacks %r' % key))
    for key in sorted(k for k in obj if k not in ENVELOPE_KEYS):
        findings.append(Finding('2:unknown_key', 'the line has the key %r, which section 6.1 does not name' % key))
    event_id = obj.get('event_id')
    if 'event_id' in obj and not _is_str(event_id):
        findings.append(Finding('6.1:event_id', 'event_id is not a non-empty string'))
    event_type = obj.get('type')
    known_type = _in(EVENT_TYPES, event_type)
    if 'type' in obj and not known_type:
        findings.append(Finding('6.1:type', 'type is not an event type of section 6.3'))
    payload = obj.get('payload')
    if 'payload' in obj and not isinstance(payload, dict):
        findings.append(Finding('6.1:payload', 'payload is not a JSON object'))
    findings.extend(_check_seq(obj, number, state))
    if 'appended_at' in obj and not _is_time(obj['appended_at']):
        findings.append(Finding('6.1:appended_at', 'appended_at is not a UTC time YYYY-MM-DDTHH:MM:SS[.fraction]Z '
                                'that exists on the calendar'))
    duplicate_of = None
    key = _without_order(obj)
    if key is None:
        findings.append(Finding('6.1:json', 'the line cannot be written back as JSON text to compare it with other lines'))
    if _is_str(event_id) and event_id in state.first_line:
        first, earlier = state.first_line[event_id]
        if key is not None and key == earlier:
            duplicate_of = first
        else:
            findings.append(Finding('6.1:duplicate_event_id', 'event_id %r is on line %d with other content '
                                    '(reading: only an identical repeat is an ignored duplicate)' % (event_id, first)))
    if known_type:
        findings.extend(_check_task_id(obj, event_type, payload))
        findings.extend(_check_fence(obj, event_type))
    elif 'fencing_token' in obj:
        findings.extend(_check_fence(obj, None))
    if 'corrects' in obj:
        corrects = obj['corrects']
        if not (_is_str(corrects) and corrects in state.first_line):
            findings.append(Finding('6.1:corrects', 'corrects is not the event_id of an earlier line (reading)'))
    if known_type and isinstance(payload, dict):
        findings.extend(check_payload(event_type, payload))
    if _is_str(event_id) and event_id not in state.first_line:
        state.first_line[event_id] = (number, key)
    return LineReport(number, obj, findings, duplicate_of)


def check_log(data):
    """Check an event log given as bytes (or as text, which is encoded as UTF-8 first). Returns a LogReport.

    The text as a whole must not start with a byte-order mark and must hold no CR byte (section 2). Lines are split at
    LF; a last empty line after the final LF is not a line. Every line counts for seq, an ignored duplicate included
    (reading)."""
    if isinstance(data, str):
        raw = data.encode('utf-8', 'surrogatepass')
    elif isinstance(data, (bytes, bytearray)):
        raw = bytes(data)
    else:
        raise TypeError('check_log takes bytes or str, not %s' % type(data).__name__)
    text_findings = []
    if raw.startswith(_BOM):
        text_findings.append(Finding('2:bom', 'the text starts with a byte-order mark'))
    if b'\r' in raw:
        text_findings.append(Finding('2:cr', 'the text holds a CR byte; line ends are LF only'))
    parts = raw.split(b'\n')
    if parts[-1] == b'':
        parts.pop()
    state = _LogState()
    return LogReport(text_findings, [_check_line(n, part, state) for n, part in enumerate(parts, 1)])


# The ci_fetch record of specification 2 revision 17, section 6.2 (task TASK-198; DEF-0051).
CI_FETCH_TYPE = 'ci_fetch'
CI_FETCH_KEYS = frozenset({'run_id', 'result', 'reason', 'run', 'jobs'})
CI_FETCH_RUN_KEYS = frozenset({'id', 'head_sha', 'head_branch', 'event', 'path', 'run_attempt', 'status', 'conclusion'})
CI_FETCH_JOB_KEYS = frozenset({'id', 'name', 'conclusion', 'steps'})
CI_FETCH_STEP_KEYS = frozenset({'number', 'name', 'conclusion'})
CI_FETCH_REASONS = frozenset({'argument', 'connect', 'status', 'size', 'json', 'form', 'pages'})
_CI_RUN_ID = re.compile('[1-9][0-9]*')


def _ci_positive(value):
    return type(value) is int and 0 < value < 2 ** 63  # the reader's own bound (ci_read._positive)


def _ci_text_or_none(value):
    return value is None or _is_ci_run_text(value)


def _is_ci_fetch_job(job):
    if not isinstance(job, dict) or set(job) != CI_FETCH_JOB_KEYS:
        return False
    if not (_ci_positive(job['id']) and _is_ci_run_text(job['name']) and _ci_text_or_none(job['conclusion'])
            and isinstance(job['steps'], list)):
        return False
    return all(isinstance(s, dict) and set(s) == CI_FETCH_STEP_KEYS and _ci_positive(s['number'])
               and _is_ci_run_text(s['name']) and _ci_text_or_none(s['conclusion']) for s in job['steps'])


def _is_ci_fetch_value(value):
    if not isinstance(value, dict) or set(value) != CI_FETCH_KEYS:
        return False
    run_id = value['run_id']
    if (not isinstance(run_id, str) or len(run_id) > 19 or not _CI_RUN_ID.fullmatch(run_id)
            or not _ci_positive(int(run_id))):
        return False
    result, reason, run, jobs = value['result'], value['reason'], value['run'], value['jobs']
    if result == 'refused':
        return isinstance(reason, str) and reason in CI_FETCH_REASONS and run is None and jobs is None
    if result != 'read' or reason is not None or not isinstance(run, dict) or set(run) != CI_FETCH_RUN_KEYS:
        return False
    if not (_ci_positive(run['id']) and str(run['id']) == run_id and _ci_positive(run['run_attempt'])
            and all(_is_ci_run_text(run[k]) for k in ('head_sha', 'head_branch', 'event', 'path', 'status'))
            and _ci_text_or_none(run['conclusion'])):
        return False
    return isinstance(jobs, list) and all(_is_ci_fetch_job(j) for j in jobs)


def _is_ci_fetch_id(record_id, run_id):
    return isinstance(record_id, str) and re.fullmatch('ci-fetch-' + run_id + '-[0-9a-f]{64}', record_id) is not None


def check_ci_fetch(record, where='record'):
    """The ci_fetch rule of specification 2 section 6.2 (revision 17; task TASK-198), for one record (a dict): a record with
    the key is an observation of evidence_type ci_fetch and source_class deterministic_tool_local about a task, its value is
    exactly the answer of the core's reader of one CI run (ci_read.fetch_value) and its record_id has the form
    ci-fetch-<run_id>-<64 hex>. The digest itself is not recomputed here (this module imports nothing new); the reader of the
    facts must recompute it with ci_read.fetch_record_id. Every finding is "6.2:ci_fetch"; a record without the key gets none
    (the name ci_fetch alone is not reserved). The specification lists no forbidden key for this record, so none is refused
    here; the recorder is not checked to name the core."""
    if 'ci_fetch' not in record:
        return []
    findings = []

    def bad(text):
        findings.append(Finding('6.2:ci_fetch', '%s %s' % (where, text)))

    if record.get('evidence_type') != CI_FETCH_TYPE:
        bad('carries ci_fetch, but its evidence_type is not %r' % CI_FETCH_TYPE)
    if record.get('fact_kind') != 'observation':
        bad('carries ci_fetch, but its fact_kind is not observation')
    if record.get('source_class') != 'deterministic_tool_local':
        bad('carries ci_fetch, but its source_class is not deterministic_tool_local')
    if not _matches(_TASK, record.get('subject')):
        bad('carries ci_fetch, but its subject is not "TASK-" followed by digits')
    value = record['ci_fetch']
    if not _is_ci_fetch_value(value):
        bad('ci_fetch is not an answer of the reader of one CI run')
    elif not _is_ci_fetch_id(record.get('record_id'), value['run_id']):
        bad('record_id is not "ci-fetch-<run_id>-" and 64 lowercase hex digits')
    return findings


# The held_decision record of specification 2 revision 20, section 6.2 (task TASK-202; DEF-0171).
HELD_DECISION_TYPE = 'held_decision'
HELD_DECISION_KEYS = frozenset({'decision_id', 'file_sha256', 'model', 'session', 'line'})
HELD_DECISION_RECORD_KEYS = frozenset(RECORD_REQUIRED + ('evidence_type', 'held_decision'))
_DECISION_ID = re.compile('[A-Za-z0-9-]+')


def _is_held_decision_value(value):
    if not isinstance(value, dict) or set(value) != HELD_DECISION_KEYS:
        return False
    return (_matches(_DECISION_ID, value['decision_id']) and _matches(_HASH, value['file_sha256'])
            and _is_ci_run_text(value['model']) and _is_ci_run_text(value['session']) and _is_int(value['line'], 1))


def check_held_decision(record, where='record'):
    """The held_decision rule of specification 2 section 6.2 (revision 20; task TASK-202), for one record (a dict): a record
    with the key is an observation of evidence_type held_decision and source_class deterministic_tool_local about a task;
    its value is exactly decision_id (ASCII letters, digits and "-"), file_sha256 (64 lowercase hex digits), model and
    session (non-empty texts) and line (a positive integer, not a boolean); its record_id is
    held-decision-<decision_id>-<file_sha256>; and the record holds no other key than the seven the specification names.
    Every finding is "6.2:held_decision"; a record without the key gets none (the name held_decision alone is not
    reserved). The recorder is not checked to name the core; apart from its form the value is the writer's statement."""
    if 'held_decision' not in record:
        return []
    findings = []

    def bad(text):
        findings.append(Finding('6.2:held_decision', '%s %s' % (where, text)))

    for key in sorted((k for k in record if k not in HELD_DECISION_RECORD_KEYS), key=repr):
        bad('carries held_decision and the key %r, which that record does not hold' % (key,))
    if record.get('evidence_type') != HELD_DECISION_TYPE:
        bad('carries held_decision, but its evidence_type is not %r' % HELD_DECISION_TYPE)
    if record.get('fact_kind') != 'observation':
        bad('carries held_decision, but its fact_kind is not observation')
    if record.get('source_class') != 'deterministic_tool_local':
        bad('carries held_decision, but its source_class is not deterministic_tool_local')
    if not _matches(_TASK, record.get('subject')):
        bad('carries held_decision, but its subject is not "TASK-" followed by digits')
    value = record['held_decision']
    if not _is_held_decision_value(value):
        bad('held_decision is not exactly decision_id, file_sha256, model, session and line of their forms')
    elif record.get('record_id') != 'held-decision-%s-%s' % (value['decision_id'], value['file_sha256']):
        bad('record_id is not "held-decision-<decision_id>-<file_sha256>"')
    return findings


# The held_acceptance record of specification 2 revision 23, section 6.2 (task TASK-240; DEF-0176); its second form,
# with open_items, is that of revision 35 (task TASK-370; DM A83).
HELD_ACCEPTANCE_KEYS = (frozenset({'task_content_hash'}), frozenset({'task_content_hash', 'open_items'}))
HELD_ACCEPTANCE_RECORD_KEYS = frozenset(RECORD_REQUIRED + ('approval_binding', 'decision_ref', 'commit', 'held_acceptance'))


def _is_open_items(value):
    return (isinstance(value, dict) and value != {}
            and all(_matches(_ITEM, item) and _is_str(reason) for item, reason in value.items()))


def check_held_acceptance(record, where='record'):
    """The held_acceptance rule of specification 2 section 6.2 (revision 23; task TASK-240), for one record (a dict): a
    record with the key is an authority record of source_class decision_agent about a task; its value is exactly
    task_content_hash (64 lowercase hex digits), or exactly that and open_items (a non-empty object from item ids,
    "DEF-" followed by digits, to non-empty strings; revision 35, task TASK-370); its approval_binding is {kind:
    acceptance, hash: the task_content_hash}; it has a commit and a decision_ref of ASCII letters, digits and "-";
    its record_id is
    held-acceptance-<task_content_hash>-<decision_ref>; and it holds no other key than record_id, fact_kind,
    source_class, recorder, subject, approval_binding, decision_ref, commit and held_acceptance. Every finding is
    "6.2:held_acceptance"; a record without the key gets none. The recorder is not checked to name the core, the commit
    is not checked against the hash, whether the task touched the items is not checked, and apart from its form the
    record is the writer's statement."""
    if 'held_acceptance' not in record:
        return []
    findings = []

    def bad(text):
        findings.append(Finding('6.2:held_acceptance', '%s %s' % (where, text)))

    for key in sorted((k for k in record if k not in HELD_ACCEPTANCE_RECORD_KEYS), key=repr):
        bad('carries held_acceptance and the key %r, which that record does not hold' % (key,))
    if record.get('fact_kind') != 'authority':
        bad('carries held_acceptance, but its fact_kind is not authority')
    if record.get('source_class') != 'decision_agent':
        bad('carries held_acceptance, but its source_class is not decision_agent')
    if not _matches(_TASK, record.get('subject')):
        bad('carries held_acceptance, but its subject is not "TASK-" followed by digits')
    if 'commit' not in record:
        bad('carries held_acceptance, but no commit')
    ref = record.get('decision_ref')
    if not _matches(_DECISION_ID, ref):
        bad('carries held_acceptance, but its decision_ref is not ASCII letters, digits and "-"')
    value = record['held_acceptance']
    if not (isinstance(value, dict) and set(value) in HELD_ACCEPTANCE_KEYS and _matches(_HASH, value['task_content_hash'])):
        bad('held_acceptance is not exactly task_content_hash, 64 lowercase hex digits, or that and open_items')
        return findings
    if 'open_items' in value and not _is_open_items(value['open_items']):
        bad('open_items is not a non-empty object from "DEF-" followed by digits to non-empty strings')
    digest = value['task_content_hash']
    if record.get('approval_binding') != {'kind': 'acceptance', 'hash': digest}:
        bad('approval_binding is not {kind: acceptance, hash: the task_content_hash}')
    if _matches(_DECISION_ID, ref) and record.get('record_id') != 'held-acceptance-%s-%s' % (digest, ref):
        bad('record_id is not "held-acceptance-<task_content_hash>-<decision_ref>"')
    return findings


# The scope review record of specification 2 revision 42, section 6.2 (task TASK-353; DEF-0030).
HELD_SCOPE_REVIEW_KEYS = frozenset({'from', 'to', 'claims'})
HELD_SCOPE_REVIEW_RECORD_KEYS = frozenset(
    RECORD_REQUIRED + ('approval_binding', 'decision_ref', 'commit', 'refers_to', 'held_scope_review'))


def check_held_scope_review(record, where='record'):
    """The held_scope_review rule of specification 2 section 6.2 (revision 42; task TASK-353), for one record (a dict):
    a record with approval_binding kind scope_review has the key held_scope_review; a record with the key is an authority
    record of source_class decision_agent whose value is exactly from (null or a commit id), to (a commit id) and claims
    (a list of commit ids, each once; empty when from is null); its subject and commit are to; its record_id is
    scope-review-<to>; its approval_binding has exactly kind scope_review and a hash; it has a decision_ref of ASCII
    letters, digits and "-"; it has refers_to, 64 lowercase hex digits, exactly when claims is not empty; and it holds
    no other key than record_id, fact_kind, source_class, recorder, subject, approval_binding, decision_ref, commit,
    refers_to and held_scope_review. Every finding is "6.2:held_scope_review". The form of the binding's hash
    is checked by the rule 6.2:approval_binding; what is not checked is stated under the module's limits."""
    findings = []

    def bad(text):
        findings.append(Finding('6.2:held_scope_review', '%s %s' % (where, text)))

    binding = record.get('approval_binding')
    if 'held_scope_review' not in record:
        if isinstance(binding, dict) and binding.get('kind') == 'scope_review':
            bad('has approval_binding kind scope_review, but no held_scope_review')
        return findings
    for key in sorted((k for k in record if k not in HELD_SCOPE_REVIEW_RECORD_KEYS), key=repr):
        bad('carries held_scope_review and the key %r, which that record does not hold' % (key,))
    if record.get('fact_kind') != 'authority':
        bad('carries held_scope_review, but its fact_kind is not authority')
    if record.get('source_class') != 'decision_agent':
        bad('carries held_scope_review, but its source_class is not decision_agent')
    if not _matches(_DECISION_ID, record.get('decision_ref')):
        bad('carries held_scope_review, but its decision_ref is not ASCII letters, digits and "-"')
    value = record['held_scope_review']
    if not (isinstance(value, dict) and set(value) == HELD_SCOPE_REVIEW_KEYS
            and (value['from'] is None or _matches(_COMMIT, value['from'])) and _matches(_COMMIT, value['to'])
            and isinstance(value['claims'], list) and all(_matches(_COMMIT, c) for c in value['claims'])
            and len(set(value['claims'])) == len(value['claims'])):
        bad('held_scope_review is not exactly from (null or a commit id), to (a commit id) and claims (a list of commit '
            'ids, each once)')
        return findings
    to, claims = value['to'], value['claims']
    if value['from'] is None and claims:
        bad('held_scope_review has claims, but its from is null')
    if record.get('subject') != to or record.get('commit') != to:
        bad('subject and commit are not the to of held_scope_review')
    if record.get('record_id') != 'scope-review-' + to:
        bad('record_id is not "scope-review-<to>"')
    if not (isinstance(binding, dict) and set(binding) == {'kind', 'hash'} and binding['kind'] == 'scope_review'):
        bad('approval_binding is not {kind: scope_review, hash}')
    if claims and not _matches(_HASH, record.get('refers_to')):
        bad('has claims, but its refers_to is not an event id of 64 lowercase hex digits')
    if not claims and 'refers_to' in record:
        bad('has refers_to, but no claim')
    return findings


# The deferred_item record of specification 2 revision 26, section 6.2 (task TASK-245; DEF-0158).
_ITEM = re.compile(r'DEF-[0-9]+')
DEFERRED_ITEM_KEYS = {
    'opened': frozenset({'action', 'title', 'why', 'resume_when', 'resolve_in', 'blocks_release', 'paths'}),
    'accepted_limit': frozenset({'action', 'title', 'why', 'task', 'paths'}),
    'closed': frozenset({'action', 'evidence'}),
    'dropped': frozenset({'action', 'why'}),
}
# Each other value of the key: the test it passes and the words of its finding.
_DEFERRED_VALUES = {
    'title': (_is_str, 'a non-empty string'),
    'why': (_is_str, 'a non-empty string'),
    'resume_when': (_is_str, 'a non-empty string'),
    'resolve_in': (_is_str, 'a non-empty string'),
    'evidence': (_is_str, 'a non-empty string'),
    'blocks_release': (lambda v: isinstance(v, bool), 'true or false'),
    'task': (lambda v: _matches(_TASK, v), '"TASK-" followed by digits'),
    'paths': (_is_read_paths, 'a list of distinct non-empty strings'),
}


def check_deferred_item(record, where='record'):
    """The deferred_item rule of specification 2 section 6.2 (revision 26; task TASK-245), for one record (a dict): a
    record with the key is a claim of source_class agent_declared whose subject is "DEF-" followed by digits; the value
    is an object with an action and exactly the other keys of that action, each of its form; its record_id is
    deferred-<subject>-opened for opened and accepted_limit and deferred-<subject>-ended for closed and dropped; a
    closed record has a commit and no other action's record has one; and the record holds no other key than record_id,
    fact_kind, source_class, recorder, subject, deferred_item and that commit. Every finding is "6.2:deferred_item"; a
    record without the key gets none. Not checked here: the envelope (a task_id is refused by the rule of section 6.1; a
    fencing token and the event type are not looked at), whether the evidence of a closed record holds, and the state of
    the item: apart from its form the record is the writer's statement."""
    if 'deferred_item' not in record:
        return []
    findings = []

    def bad(text):
        findings.append(Finding('6.2:deferred_item', '%s %s' % (where, text)))

    value = record['deferred_item']
    action = value.get('action') if isinstance(value, dict) else None
    closed = action == 'closed'
    allowed = RECORD_REQUIRED + ('deferred_item',) + (('commit',) if closed else ())
    for key in sorted((k for k in record if k not in allowed), key=repr):
        bad('carries deferred_item and the key %r, which that record does not hold' % (key,))
    if record.get('fact_kind') != 'claim':
        bad('carries deferred_item, but its fact_kind is not claim')
    if record.get('source_class') != 'agent_declared':
        bad('carries deferred_item, but its source_class is not agent_declared')
    subject = record.get('subject')
    if not _matches(_ITEM, subject):
        bad('carries deferred_item, but its subject is not "DEF-" followed by digits')
    if not _in(DEFERRED_ITEM_KEYS, action):
        bad('deferred_item is not an object whose action is opened, accepted_limit, closed or dropped')
        return findings
    if set(value) != DEFERRED_ITEM_KEYS[action]:
        bad('deferred_item does not hold exactly the keys of the action %s' % action)
    for key in sorted(k for k in DEFERRED_ITEM_KEYS[action] if k != 'action' and k in value):
        test, words = _DEFERRED_VALUES[key]
        if not test(value[key]):
            bad('deferred_item %s is not %s' % (key, words))
    if closed and 'commit' not in record:
        bad('closes a deferred item, but has no commit')
    end = 'ended' if action in ('closed', 'dropped') else 'opened'
    if _matches(_ITEM, subject) and record.get('record_id') != 'deferred-%s-%s' % (subject, end):
        bad('record_id is not "deferred-%s-%s"' % (subject, end))
    return findings
