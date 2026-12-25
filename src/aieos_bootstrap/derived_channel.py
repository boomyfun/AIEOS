"""The derived-channel check (task TASK-193; the FIRST of the two tasks of DEF-0051; specification 2 section 10 point 11, rules
(A) to (F), settled as a design by revision 15 and (E) changed by revisions 16, 38 and 39; decisions D-8330, D-8341, D-8429): a pure function that says, for each record, whether
the record keeps the class it states or counts as ``agent_declared``. It starts no process, opens no file, reads no clock, no
environment and no network; it imports the standard library only (re). Since task TASK-201 (DEF-0051) the evaluation applies it
between the records it keeps and the governor (the module evaluation, its function _channel): a lowered record reaches the
governor as ``agent_declared``, with the exceptions that module states; this module itself changes no record.

``check_records(records, facts)`` returns a mapping with exactly the keys ``results`` and ``findings``. For a malformed argument
``results`` is [] and ``findings`` holds exactly one mapping {reason, detail} (reason ``records`` or ``facts``; the answer is all or
nothing); otherwise ``findings`` is [] and ``results`` holds one mapping per record, in the order of ``records``, with the keys
record_id, stated_class, standing and reasons. ``standing`` is the stated class (the record keeps it) or ``agent_declared`` (the
record is lowered); no other value exists, and a record is never given a class above the one it states. ``reasons`` lists, in the
order of the rules, why a record was lowered (empty for a kept record). It never raises an Exception (an unexpected one is
refused with the reason ``records`` and a detail naming its type); a BaseException that is not an Exception passes through; it
changes no argument.

Every rule only withholds standing, and a fact that is missing, unreadable or ambiguous lowers the record (specification 2 :285). A key of a record that is present is judged whatever its value: a present null
approval_binding, decision_ref or models, a kind or an outcome that is not a text, lowers the record and never refuses the
call.
A fact is one that the core recorded or that a pinned check re-derived; the module does not fetch or read anything: the CALLER
supplies the facts as plain data, as loaded from JSON. The ``facts`` mapping may hold only these keys, each a list (a key that
is absent is an empty list): approvals ({task, contract_hash}, in the order of the log), held_decisions ({task,
decision_id}; task TASK-203),
acceptances (record ids of the held_acceptance records the log holds; task TASK-241), change_requests and baselines (a
SHA-256 each), submitted_commits ({task, commit}), leases ({task, fencing_token}), events ({record_id, task_id, optional fencing_token}: the envelope of the event that added the record),
ci_runs ({task, commit, gate, run_id, job_id, step, conclusion}), derivations ({record_id, commit_or_event}),
commit_models ({commit, model}), core_records (record ids that the core itself wrote) and bound_exceptions (record ids).

The rules, as this module reads them (a reading of the text of specification 2 :286-291, stated so that it can be checked):
(A) an authority or review record is judged by its approval_binding {kind, hash} and its decision_ref: kind ``contract`` is
resolved by the LAST approval of the record's subject task (the selection of base_inputs._approval_and_record) holding the same
contract_hash; the kinds ``change_request`` and ``baseline`` by the hash among the matching facts; the kind
``acceptance`` only for a record of class decision_agent that itself carries held_acceptance and whose own record_id is
among acceptances, whatever its hash (specification 2 revision 24, point 11; task TASK-241); a
decision_ref by an entry of held_decisions of the record's subject task with that decision_id, only for a record of class
decision_agent or same_lineage_review, never human_authority (specification 2 revision 20, point 11; task TASK-203);
a same_lineage_review record rests on the decision it names, so one with no decision_ref is lowered whatever its
approval_binding (task TASK-210; DEF-0174); ``recorder``, ``session``, ``models`` and any quoted text are never support.
(B) a record that names a ``commit`` keeps its class only if that commit is among the submitted_commits of its subject task
(the trailers are never read). (C) the attribution of origin: a record whose event envelope carries a fencing token that
matches a lease of the event's task counts as ``agent_declared`` (the implementer's session submitted it through the core),
unless its id is among bound_exceptions; a token that matches no lease lowers it; an envelope without the key fencing_token is not
attributed and the record is judged by the other rules; an envelope whose fencing_token is not a mapping lowers it; a record
whose envelope is not among the events is lowered. (D) a
``models.implementer`` is compared with the model that commit_models names for the record's commit, and only then; with no such
fact the record is lowered; a different model lowers it; the trailer AIEOS-Implementer is never read. (E) a record of class
``deterministic_tool_external_ci`` keeps its class only if it carries ``ci_run`` {run_id, job_id, step} and is bound by its
gate (a text G and digits) when it has no evidence_type key, or, when it has no gate key, by the evidence_type ``build``,
``lint``, ``unit_test``, ``integration_test``, ``property_test``, ``deterministic_rule`` or ``static_security_analysis`` (the
last five from revision 38); a record with both keys is lowered, whatever their values (revision 39); an entry of ci_runs of the
same run_id, job_id and step holds that binding in its ``gate`` and the record's subject and commit, and its conclusion is
``success`` (the record's outcome ``pass``) or ``failure`` (``fail``); any other case lowers it, also entries of one run, job
and step that differ in the task, the commit or the conclusion (only the ``gate`` value may differ). The record's
dimension is not bound. (F) a record that carries ``derived_from`` keeps its class only if derivations has
its record_id with that commit or event. A record_id that occurs more than once in ``records`` lowers every record with that id.
The classes: agent_declared stays as it is; deterministic_tool_external_ci follows its class rule (E); deterministic_tool_local
keeps its class only if its id is among core_records or derivations; human_authority, decision_agent and same_lineage_review
follow their class rule (A) (they need an approval_binding or a decision_ref, and same_lineage_review needs a decision_ref);
cross_vendor_review, delegate_ai and any other
class are lowered. Besides its class rule, each of the classes that has a rule is also judged by (B), (D) and (F) where the
record carries the key they read (commit, models, derived_from), and by (C) always (every such record needs its envelope).

Limits (the caller's duties and open points): the module never learns who held a lease: the local store
drops leases and the log carries the token and not the session, and no caller supplies leases today, so a record whose event
carries a fencing token is lowered; a CI record without a ``ci_run`` is lowered by rule (E); ``derived_from`` is this module's
reading of rule (F), not a key of specification 2 section 6.2; a bound exception never keeps a class by itself. A record of the
external CI class and of a test type that this check does not lower says only that the step of that type ended with that result:
it does not show that a test covers the change, and code of the head can make the step succeed (DEF-0162). One step can meet the
property_test entries of several articles, by type only: it does not show that a property concerns the invariant. No fact shows
that the step that a record of the external CI class names ran its check: in a run of the task branch whose detect step found no
task the step of each of the seven types also ends in success, and rule (E) lowers no record for that (DEF-0115); ci_evidence
refuses such a run by its log. The arguments are plain
data as loaded from JSON; a crafted subclass of dict, list or str whose methods answer differently on each call is outside
the reading.
"""
import re

AGENT_DECLARED = 'agent_declared'
_CI = 'deterministic_tool_external_ci'
_LOCAL = 'deterministic_tool_local'
_AUTHORITY = frozenset({'human_authority', 'decision_agent', 'same_lineage_review'})
_BINDINGS = frozenset({'contract', 'acceptance', 'change_request', 'baseline'})
_FACT_KEYS = ('approvals', 'held_decisions', 'acceptances', 'change_requests', 'baselines', 'submitted_commits', 'leases',
              'events', 'ci_runs', 'derivations', 'commit_models', 'core_records', 'bound_exceptions')
_ENTRY_KEYS = {
    'approvals': ('task', 'contract_hash'),
    'held_decisions': ('task', 'decision_id'),
    'submitted_commits': ('task', 'commit'),
    'leases': ('task', 'fencing_token'),
    'ci_runs': ('task', 'commit', 'gate', 'run_id', 'job_id', 'step', 'conclusion'),
    'derivations': ('record_id', 'commit_or_event'),
    'commit_models': ('commit', 'model'),
}
_TEXT_LISTS = ('acceptances', 'change_requests', 'baselines', 'core_records', 'bound_exceptions')
_HELD_CLASSES = frozenset({'decision_agent', 'same_lineage_review'})
_OUTCOME_FOR = (('pass', 'success'), ('fail', 'failure'))
_HASH = re.compile(r'[0-9a-f]{64}')
_GATE = re.compile(r'G[0-9]+')
_TYPES = ('build', 'lint', 'unit_test', 'integration_test', 'property_test', 'deterministic_rule', 'static_security_analysis')


def _answer(results, findings):
    return {'results': results, 'findings': findings}


def _refused(reason, detail):
    return _answer([], [{'reason': reason, 'detail': detail}])


def _text(value):
    return isinstance(value, str) and value != ''


def _facts_error(facts):
    """The first malformed part of facts as a short text, or None."""
    if not isinstance(facts, dict):
        return 'facts is not a mapping'
    for key in facts:
        if key not in _FACT_KEYS:
            return 'facts holds a key that is not one of the thirteen: ' + str(key)[:40]
    for key in _FACT_KEYS:
        value = facts.get(key, [])
        if not isinstance(value, list):
            return 'facts[%s] is not a list' % key
        if key in _TEXT_LISTS:
            if not all(_text(x) for x in value):
                return 'facts[%s] holds an item that is not a non-empty text' % key
            if key in ('change_requests', 'baselines') and not all(_HASH.fullmatch(x) for x in value):
                return 'facts[%s] holds an item that is not a SHA-256' % key
        elif key == 'events':
            for item in value:
                if not isinstance(item, dict) or not set(item) <= {'record_id', 'task_id', 'fencing_token'}:
                    return 'facts[events] holds an item that is not a mapping of record_id, task_id and fencing_token'
                if not _text(item.get('record_id')) or not _text(item.get('task_id')):
                    return 'facts[events] holds an item with no record_id or task_id'
        else:
            keys = _ENTRY_KEYS[key]
            for item in value:
                if not isinstance(item, dict) or set(item) != set(keys):
                    return 'facts[%s] holds an item that is not a mapping with exactly %s' % (key, ', '.join(keys))
                if not all(isinstance(item[k], dict) if k == 'fencing_token' else _text(item[k]) for k in keys):
                    return 'facts[%s] holds an item with a value of the wrong form' % key
    return None


def _records_error(records):
    if not isinstance(records, list):
        return 'records is not a list'
    for n, record in enumerate(records, 1):
        if not isinstance(record, dict):
            return 'record %d is not a mapping' % n
        if not _text(record.get('record_id')):
            return 'record %d has no record_id that is a non-empty text' % n
    return None


def _last_approval(approvals, task):
    found = [a for a in approvals if a['task'] == task]
    return found[-1] if found else None


def _authority_reasons(record, facts):
    """Rule (A): why the support of an authority or review record does not resolve (an empty list when it does)."""
    reasons = []
    has_binding = 'approval_binding' in record
    has_ref = 'decision_ref' in record
    if not has_binding and not has_ref:
        return ['(A) no approval_binding and no decision_ref: nothing to resolve']
    binding = record.get('approval_binding')
    ref = record.get('decision_ref')
    if has_binding:
        if (not isinstance(binding, dict) or not isinstance(binding.get('kind'), str) or binding['kind'] not in _BINDINGS
                or not _text(binding.get('hash'))):
            reasons.append('(A) the approval_binding is not {kind, hash} of a known kind')
        else:
            kind, digest = binding['kind'], binding['hash']
            if kind == 'contract':
                last = _last_approval(facts['approvals'], record.get('subject'))
                if last is None or last['contract_hash'] != digest:
                    reasons.append('(A) no last approval of the subject task holds this contract_hash')
            elif kind == 'acceptance':
                if not ('held_acceptance' in record and record.get('source_class') == 'decision_agent'
                        and record['record_id'] in facts['acceptances']):
                    reasons.append('(A) no recorded acceptance: only a held_acceptance record of the log resolves, for itself')
            elif digest not in facts['change_requests' if kind == 'change_request' else 'baselines']:
                reasons.append('(A) no recorded %s holds this hash' % kind)
    if record.get('source_class') == 'same_lineage_review' and not has_ref:
        reasons.append('(A) a review rests on the decision it names: it has no decision_ref')
    if has_ref and record.get('source_class') not in _HELD_CLASSES:
        reasons.append('(A) a held decision resolves only a decision_agent or same_lineage_review record')
    elif has_ref and (not _text(ref) or not any(
            d['task'] == record.get('subject') and d['decision_id'] == ref for d in facts['held_decisions'])):
        reasons.append('(A) the decision named by decision_ref is not among the decisions the core holds')
    return reasons


def _ci_binding(record):
    """What a record of the external CI class that does not have both keys gate and evidence_type is bound by: its gate when
    it is a text G and digits; with no gate key, its evidence_type when it is exactly one of _TYPES; otherwise None
    (specification 2 section 10 point 11 (E))."""
    if 'gate' in record:
        gate = record['gate']
        return gate if isinstance(gate, str) and _GATE.fullmatch(gate) else None
    kind = record.get('evidence_type')
    return kind if isinstance(kind, str) and kind in _TYPES else None


def _ci_reasons(record, facts):
    """Rule (E) for a record of the external CI class."""
    run = record.get('ci_run')
    if not isinstance(run, dict) or set(run) != {'run_id', 'job_id', 'step'} or not all(_text(run[k]) for k in run):
        return ['(E) the record carries no ci_run {run_id, job_id, step}']
    if 'gate' in record and 'evidence_type' in record:
        return ['(E) the record has both the key gate and the key evidence_type: it is bound by neither']
    binding = _ci_binding(record)
    if binding is None:
        return ['(E) the record has neither a gate G and digits nor, without a gate key, an evidence_type that is one of '
                + ', '.join(_TYPES)]
    same = [e for e in facts['ci_runs'] if (e['run_id'], e['job_id'], e['step']) == (run['run_id'], run['job_id'], run['step'])]
    if not same:
        return ['(E) no re-fetched step of that run, job and step is among the facts']
    if any((e['task'], e['commit'], e['conclusion']) != (same[0]['task'], same[0]['commit'], same[0]['conclusion'])
           for e in same):
        return ['(E) two entries for the same run, job and step disagree']
    entry = next((e for e in same if e['gate'] == binding), None)
    if entry is None or (entry['task'], entry['commit']) != (record.get('subject'), record.get('commit')):
        return ['(E) the step is not bound to the record\'s task, commit and gate or type']
    outcome = record.get('outcome')
    wanted = dict(_OUTCOME_FOR).get(outcome) if isinstance(outcome, str) else None
    if entry['conclusion'] not in ('success', 'failure') or wanted != entry['conclusion']:
        return ['(E) the step did not conclude with a result that agrees with the record\'s outcome']
    return []


def _origin_reasons(record, facts):
    """Rule (C): the attribution of origin through the event envelope and the leases."""
    rid = record['record_id']
    envelopes = [e for e in facts['events'] if e['record_id'] == rid]
    if not envelopes:
        return ['(C) the record is not among the events: its origin cannot be attributed']
    if any(e != envelopes[0] for e in envelopes):
        return ['(C) two envelopes for the record disagree']
    envelope = envelopes[0]
    if 'fencing_token' not in envelope:
        return []
    token = envelope['fencing_token']
    if not isinstance(token, dict):
        return ['(C) the fencing token of the event is not a mapping']
    matching = [lease for lease in facts['leases'] if lease['task'] == envelope['task_id'] and lease['fencing_token'] == token]
    if not matching:
        return ['(C) the fencing token of the event matches no lease of its task']
    if rid in facts['bound_exceptions']:
        return []
    return ['(C) the event carries the fencing token of a lease of the task: submitted through the implementer\'s lease']


def _record_reasons(record, facts, duplicate):
    """The reasons why one record is lowered, in the order of the rules, or [] when it keeps its class."""
    stated = record.get('source_class')
    if not _text(stated):
        return ['the record states no source_class']
    if stated == AGENT_DECLARED:
        return []
    reasons = []
    if duplicate:
        reasons.append('the record_id occurs more than once')
    if stated == _CI:
        reasons += _ci_reasons(record, facts)
    elif stated == _LOCAL:
        if record['record_id'] not in facts['core_records'] and not any(
                d['record_id'] == record['record_id'] for d in facts['derivations']):
            reasons.append('the core did not write it and no pinned check derived it')
    elif stated in _AUTHORITY:
        reasons += _authority_reasons(record, facts)
    else:
        reasons.append('the class has no resolving rule in this check')
        return reasons
    if 'commit' in record:
        commit = record['commit']
        if not _text(commit) or not any(c['task'] == record.get('subject') and c['commit'] == commit
                                        for c in facts['submitted_commits']):
            reasons.append('(B) the commit is not among the submitted commits of the subject task')
    if 'models' in record:
        models = record['models']
        named = [m['model'] for m in facts['commit_models'] if m['commit'] == record.get('commit')]
        implementer = models.get('implementer') if isinstance(models, dict) else None
        if not named or len(set(named)) != 1:
            reasons.append('(D) no fact names the model that made the commit')
        elif not _text(implementer) or implementer != named[0]:
            reasons.append('(D) models.implementer differs from the model that made the commit')
    if 'derived_from' in record:
        source = record['derived_from']
        if not _text(source) or not any(d['record_id'] == record['record_id'] and d['commit_or_event'] == source
                                        for d in facts['derivations']):
            reasons.append('(F) no pinned check derived the record from the commit or event it names')
    reasons += _origin_reasons(record, facts)
    return reasons


def check_records(records, facts):
    """For each record, its stated class and its standing: that class or ``agent_declared``."""
    try:
        error = _records_error(records)
        if error is not None:
            return _refused('records', error)
        error = _facts_error(facts)
        if error is not None:
            return _refused('facts', error)
        full = {key: facts.get(key, []) for key in _FACT_KEYS}
        counts = {}
        for record in records:
            counts[record['record_id']] = counts.get(record['record_id'], 0) + 1
        results = []
        for record in records:
            reasons = _record_reasons(record, full, counts[record['record_id']] > 1)
            stated = record.get('source_class')
            results.append({'record_id': record['record_id'], 'stated_class': stated if _text(stated) else None,
                            'standing': AGENT_DECLARED if reasons or not _text(stated) else stated, 'reasons': reasons})
        return _answer(results, [])
    except Exception as exc:
        return _refused('records', 'an argument could not be read: ' + type(exc).__name__)
