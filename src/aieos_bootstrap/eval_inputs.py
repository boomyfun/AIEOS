"""The inputs of an evaluation (task TASK-152; BT3b-1 of DEF-0136 and DEF-0152; decisions D-6826 to D-6829): a pure
function that assembles, from plain data, every input of evaluation.evaluate_task that a repository file can give, and
refuses when one cannot be given (D-6606 C3: derive every input, nothing hand-typed, refuse a missing input). It starts
no process, opens no file, reads no clock, no environment and no network, holds no credential and writes nothing to the
event log: the caller reads the repository through the existing readers and passes plain data; BT3b-2 appends the
records and wires the command.

``eval_inputs(task_id, evaluated_commit, policy_ref, contract, contract_sha256, changed_paths, runs, sources,
log_payloads, recorder)`` returns a mapping with exactly the keys declared, values, ci_records, evidence and refusal.
On a refusal declared and values are None, ci_records is [], evidence is None and refusal is {reason, detail}; otherwise
refusal is None. The evidence holds policy_ref, evaluated_commit, contract_sha256, ci, uncovered (a fresh copy of the
plan entries that ci_evidence could not cover, so they are not lost; this key is added to the objective's list by
D-6836 to meet AC5), already_in_log and gaps. The reasons are a closed set: argument, gap, retries, plan, risk_rules,
policy_path, ci, conflict and incomplete. It never raises an Exception; a BaseException that is not an Exception passes
through.

Checks (2) to (6) and the values mapping are the private function _assemble(contract, changed_paths, sources), and the
completeness check (9) is the private function _incomplete(derived, held); the replay of decision records calls both, so
the values and that refusal have one definition (task TASK-167; DEF-0137).

The checks, in order: (1) the arguments; (2) policy_path: a task whose changed paths include one of the five policy
source files is refused (a task cannot edit the rules that evaluate it); (3) the gaps: ``sources`` is a dict with exactly
the twelve keys (and at most levels and p_cred beside them, see below) intent_versions, owner_kept_rules, articles, default_profiles, requirement_profiles,
evidence_comparison, delegation, auto_accept, level_version, ruleset_version, policy_version and risk_rules; a value
that is None is an OPEN GAP (one further key, levels, may stand beside the twelve: it is passed to the governor as the
value levels only when it stands, it is never a gap; p_cred may stand only beside levels, and the value status
{P-CRED: PASS} is passed only where it stands, task TASK-366; no other status is passed, task TASK-365), and any open gap gives ONE refusal, reason gap, whose detail names every open gap in that
order; the answer is never a partial mapping and a fail-closed value is never passed on; no value is typed into the
module, and fixture values in the tests are not policy; (4) retries: the text of contract autonomy budgets retries,
one to three decimal digits with no sign, no space and no leading zero (except 0), 0 to 100; this departs from D-6827
C3 (a), which named the approved contract bytes: the module reads the mapping that base_inputs.contract_at gives, whose
reader already refuses a repeated key (base_inputs.py :362-:363) and returns plain values as text (:380), decided at
D-6828; (5) plan: the gate ids are the verification_plan entries' gate values in order, each G and digits (the run-made
contracts that launcher.py writes carry mappings with gate, check and args); (6) risk_rules: the list that
scope_reconcile.rules_from_policy returns, each rule exactly {match, class}; (7) the CI records through
ci_evidence.ci_evidence, called once, with typed holding one pair {dimension, evidence_type} for each type of _TYPED
(build, lint, unit_test, integration_test, property_test, deterministic_rule, static_security_analysis) of each entry of
the evidence profile that governor.derive_inputs derives from a copy of the values (task TASK-165; DEF-0159 part A;
DEF-0267): derive_inputs is called once, before ci_evidence, what it raises is held, no dimension is typed here,
and typed is passed only when it holds a pair; (8) the guard against the records already in the log, the type records
among them, in the order check all, then append; (9) the completeness check: what derive_inputs raised is acted on here,
so every refusal keeps its reason and its order, and a risk, an evidence profile or a delegation that it cannot derive is
a refusal, so the values returned are never turned into no decision. The type records have the limits that
gate_records states for type_records: build and lint cover src and tests only; a record of a test type does not show that
a test covers the change, and code of the head can make its step succeed (DEF-0162); one step can meet the property_test
entries of several articles, by type only, which does not show that a property concerns the invariant; their CI class
rests on the caller's fetched run data, and only the types of _TYPED are made. A plan entry whose check is named as one
of those types other than build and lint is not covered by this: the gate maker has no steps for it and it stays uncovered.

owner_kept_act reaches the module as the text true or false (the subset reader gives scalars as texts) and is converted
to the bool; evaluation.evaluate_task binds the field to the contract bytes again.

Limits: the module cannot check that the sources are the real policy; the producer of the sources is evaluation_sources.load_sources, and a
source it gives as None is an open gap (DEF-0156 for intent_versions). policy_ref is checked for its form and for being another commit than evaluated_commit; that the
files were read at that ref is the caller's. The policy-path rule is the exact text of five files. The module cannot
check that contract is the contract whose bytes hash to contract_sha256; the caller takes both from one
base_inputs.contract_at call. That reader refuses the self-build contracts of docs/tasks whose intent_versions keys
begin with a dot, so this assembler is for run-made contracts. The arguments are plain data as loaded from JSON; a
crafted subclass whose methods answer differently on each call is outside the guarantee. The CI class of the records is
asserted, not verified (ci_evidence). For a run-made low contract the G3 gate is constitution and CI steps can
cover it (they do not check the contract's AC1, nor the path part of its AC2; each step checks only what its own workflow
text says, with the limits that text states, listed in the docstring of gate_records; the run-made AC1 is judged by the
decision agent's review while the task is in review, decision-matrix row A82). For a run-made drafting contract the review
gate G3 stays uncovered (DEF-0153) and is listed in evidence.uncovered. Form checks of the sources (reason argument; D-6836, D-6847): a wrong form of owner_kept_rules,
evidence_comparison or auto_accept would become a silent fail-closed value in governor.derive_inputs (governor.py
:587-:590, :594, :622); a level_version or ruleset_version that is not a text would become an error record with no
decision in evaluation (governor.py :191-:193). The commit 5302a2fe said "silently" of all five sources, which is wrong
for these last two. auto_accept is checked as a dict only: a value that is not a bool gives no auto accept
(governor.py :622, :629). requirement_profiles must be a list and each of its dict entries needs a text id, because an
entry whose id is not a text never matches a traced requirement and its evidence entries would be dropped silently
(governor.py :614-:618); every other form of it stays with governor.derive_inputs. A text that UTF-8 cannot encode (a
lone surrogate) is refused as governor._text refuses it. Budgets: a contract whose autonomy is a dict with no budgets
key is refused with reason retries, as AC3 says; this departs from the objective's rule that each failed argument check
is reason argument, and an autonomy that is not a dict or a budgets that is not a dict stays reason argument (D-6847).
"""
import re

from aieos_bootstrap import ci_evidence
from aieos_bootstrap import governor

_TASK = re.compile(r'TASK-[0-9]+')
_COMMIT = re.compile(r'[0-9a-f]{40}')
_SHA256 = re.compile(r'[0-9a-f]{64}')
_GATE = re.compile(r'G[0-9]+')
_RETRIES = re.compile(r'0|[1-9][0-9]{0,2}')
_RISKS = ('low', 'medium', 'high', 'critical')
_GAPS = ('intent_versions', 'owner_kept_rules', 'articles', 'default_profiles', 'requirement_profiles',
         'evidence_comparison', 'delegation', 'auto_accept', 'level_version', 'ruleset_version', 'policy_version',
         'risk_rules')
_POLICY_PATHS = ('docs/specs/risk-rules-gov-aieos.md', 'docs/pre-genesis/constitution.md',
                 'docs/pre-genesis/assurance-model.md', 'docs/pre-genesis/decision-matrix.md',
                 'docs/specs/evaluation-policy-gov-aieos.md')
_DEPTH = 50
# The evidence types that the CI records can have (the seven of gate_records.type_records; a test holds them equal).
_TYPED = ('build', 'lint', 'unit_test', 'integration_test', 'property_test', 'deterministic_rule',
          'static_security_analysis')


def _answer(declared, values, ci_records, evidence, refusal):
    return {'declared': declared, 'values': values, 'ci_records': ci_records, 'evidence': evidence,
            'refusal': refusal}


def _refuse(reason, detail):
    return _answer(None, None, [], None, {'reason': reason, 'detail': detail})


def _text(value):
    """A non-empty string that UTF-8 can encode (a lone surrogate cannot), as governor._text takes it."""
    if not isinstance(value, str) or value == '':
        return False
    try:
        value.encode('utf-8')
    except UnicodeEncodeError:
        return False
    return True


def _texts(value):
    return isinstance(value, list) and bool(value) and all(_text(v) for v in value)


def _copy(value, depth=0):
    """A fresh copy of plain data (dict with text keys, list, str, int, float, bool, None); ValueError otherwise."""
    if depth > _DEPTH:
        raise ValueError('too deep')
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, list):
        return [_copy(v, depth + 1) for v in value]
    if isinstance(value, dict):
        out = {}
        for k, v in value.items():
            if not isinstance(k, str):
                raise ValueError('a key is not a text')
            out[k] = _copy(v, depth + 1)
        return out
    raise ValueError('not plain data')


def _argument_error(task_id, evaluated_commit, policy_ref, contract, contract_sha256, changed_paths, runs, sources,
                    log_payloads, recorder):
    """The first malformed argument as a short text, or None."""
    if not isinstance(task_id, str) or _TASK.fullmatch(task_id) is None:
        return 'task_id is not TASK- and digits'
    if not isinstance(evaluated_commit, str) or _COMMIT.fullmatch(evaluated_commit) is None:
        return 'evaluated_commit is not 40 lowercase hexadecimal characters'
    if not isinstance(policy_ref, str) or _COMMIT.fullmatch(policy_ref) is None:
        return 'policy_ref is not 40 lowercase hexadecimal characters'
    if policy_ref == evaluated_commit:
        return 'policy_ref equals evaluated_commit'
    if not isinstance(contract, dict):
        return 'contract is not a dict'
    if not _texts(contract.get('traces_to')):
        return 'contract has no traces_to that is a non-empty list of non-empty texts'
    if contract.get('risk') not in _RISKS or not isinstance(contract.get('risk'), str):
        return 'contract has no risk of low, medium, high or critical'
    if contract.get('owner_kept_act') not in ('true', 'false') or not isinstance(contract.get('owner_kept_act'), str):
        return 'contract has no owner_kept_act that is the text true or false'
    plan = contract.get('verification_plan')
    if not isinstance(plan, list) or not plan:
        return 'contract has no verification_plan that is a non-empty list'
    autonomy = contract.get('autonomy')
    if not isinstance(autonomy, dict) or ('budgets' in autonomy and not isinstance(autonomy['budgets'], dict)):
        return 'contract has no autonomy with a budgets dict'
    if not isinstance(contract_sha256, str) or _SHA256.fullmatch(contract_sha256) is None:
        return 'contract_sha256 is not 64 lowercase hexadecimal characters'
    if not _texts(changed_paths):
        return 'changed_paths is not a non-empty list of non-empty texts'
    if not isinstance(runs, list):
        return 'runs is not a list'
    if not isinstance(sources, dict) or set(sources) - {'levels', 'p_cred'} != set(_GAPS):
        return 'sources is not a dict with its twelve keys and at most levels and p_cred beside them'
    if not isinstance(log_payloads, list) or not all(isinstance(p, dict) for p in log_payloads):
        return 'log_payloads is not a list of dicts'
    if not _text(recorder):
        return 'recorder is not a non-empty text'
    return None


def _retries(autonomy):
    """(int, None) or (None, detail); autonomy is a dict whose budgets, when present, is a dict."""
    if 'budgets' not in autonomy:
        return None, 'autonomy has no budgets'
    budgets = autonomy['budgets']
    if 'retries' not in budgets:
        return None, 'budgets has no retries'
    text = budgets['retries']
    if not isinstance(text, str):
        return None, 'retries is not a text'
    if _RETRIES.fullmatch(text) is None:
        return None, 'retries is not one to three decimal digits without sign, space or leading zero'
    if int(text) > 100:
        return None, 'retries is above 100'
    return int(text), None


def _plan(plan):
    """(gate ids, None) or (None, detail)."""
    ids = []
    for entry in plan:
        if not isinstance(entry, dict):
            return None, 'a verification_plan entry is not a dict'
        gate = entry.get('gate')
        if not _text(gate):
            return None, 'a verification_plan entry has no text gate'
        if _GATE.fullmatch(gate) is None:
            return None, 'a verification_plan entry has a gate that is not G and digits'
        ids.append(gate)
    return ids, None


def _rules(rules):
    """(rules in the governor's form as copies, None) or (None, detail)."""
    if not isinstance(rules, list):
        return None, 'risk_rules is not a list'
    out = []
    for rule in rules:
        if not isinstance(rule, dict) or set(rule) != {'match', 'class'}:
            return None, 'a risk rule is not a dict with exactly the keys match and class'
        if not _texts(rule['match']):
            return None, 'a risk rule has a match that is not a non-empty list of non-empty texts'
        if not isinstance(rule['class'], str) or rule['class'] not in _RISKS:
            return None, 'a risk rule has a class that is not one of low, medium, high or critical'
        out.append({'match': list(rule['match']), 'class': rule['class']})
    return out, None


def _guard(records, log_payloads):
    """(records to append, record ids already in the log, None) or (None, None, conflicting record id)."""
    fresh, already = [], []
    for record in records:
        same = [p for p in log_payloads if p.get('record_id') == record['record_id']]
        if not same:
            fresh.append(record)
        elif all(p == record for p in same):
            already.append(record['record_id'])
        else:
            return None, None, record['record_id']
    return fresh, already, None


def _assemble(contract, changed_paths, sources):
    """(declared, values, copies of the plan entries, None), or (None, None, None, (reason, detail)): the steps of
    eval_inputs between its argument checks and its call of governor.derive_inputs, in their order. The replay of
    decision records calls it too, so the values have one definition (task TASK-167). What it raises on arguments that
    are not in the form eval_inputs checks is the caller's to catch."""
    for path in changed_paths:
        if path in _POLICY_PATHS:
            return None, None, None, ('policy_path', 'a changed path is a policy source: ' + path)
    open_gaps = [name for name in _GAPS if sources[name] is None]
    if open_gaps:
        return None, None, None, ('gap', 'open gaps: ' + ', '.join(open_gaps))
    retries, detail = _retries(contract['autonomy'])
    if detail is not None:
        return None, None, None, ('retries', detail)
    gates, detail = _plan(contract['verification_plan'])
    if detail is not None:
        return None, None, None, ('plan', detail)
    rules, detail = _rules(sources['risk_rules'])
    if detail is not None:
        return None, None, None, ('risk_rules', detail)
    if not _text(sources['policy_version']):
        return None, None, None, ('argument', 'policy_version is not a non-empty text')
    for name in ('level_version', 'ruleset_version'):
        if not _text(sources[name]):
            return None, None, None, ('argument', name + ' is not a non-empty text')
    okr = sources['owner_kept_rules']
    if not isinstance(okr, list) or not all(isinstance(r, dict) and _texts(r.get('match')) for r in okr):
        return None, None, None, ('argument', 'owner_kept_rules is not a list of dicts whose match is a non-empty list '
                                              'of non-empty texts')
    comp = sources['evidence_comparison']
    if not isinstance(comp, dict) or set(comp) != {'weakens'} or not isinstance(comp['weakens'], bool):
        return None, None, None, ('argument', 'evidence_comparison is not a dict with exactly the key weakens and a '
                                              'bool value')
    if not isinstance(sources['auto_accept'], dict):
        return None, None, None, ('argument', 'auto_accept is not a dict')
    if 'levels' in sources and not isinstance(sources['levels'], dict):
        return None, None, None, ('argument', 'levels is not a dict')
    if 'p_cred' in sources and not ('levels' in sources and isinstance(sources['p_cred'], dict)
                                    and sources['p_cred'].get('result') == 'PASS'):
        return None, None, None, ('argument', 'p_cred is not a PASS beside levels')
    reqs = sources['requirement_profiles']
    if not isinstance(reqs, list):
        return None, None, None, ('argument', 'requirement_profiles is not a list')
    if not all(_text(r.get('id')) for r in reqs if isinstance(r, dict)):
        return None, None, None, ('argument', 'a requirement profile has no text id')
    try:
        copies = {name: _copy(sources[name]) for name in _GAPS}
        plan_entries = [_copy(e) for e in contract['verification_plan']]
        levels = {'levels': _copy(sources['levels'])} if 'levels' in sources else {}
        paths = list(changed_paths)
    except ValueError as exc:
        return None, None, None, ('argument', 'a source or a plan entry is not plain data: ' + str(exc))
    values = {
        'contract': {'traces_to': list(contract['traces_to']), 'risk': contract['risk'],
                     'owner_kept_act': contract['owner_kept_act'] == 'true', 'verification_plan': gates},
        'changed_paths': paths, 'risk_rules': rules, 'owner_kept_rules': copies['owner_kept_rules'],
        'articles': copies['articles'], 'default_profiles': copies['default_profiles'],
        'requirement_profiles': copies['requirement_profiles'],
        'evidence_comparison': copies['evidence_comparison'], 'delegation': copies['delegation'],
        'auto_accept': copies['auto_accept'], 'policy_version': copies['policy_version'],
        'level_version': copies['level_version'], 'ruleset_version': copies['ruleset_version']}
    values.update(levels)
    if 'p_cred' in sources:
        values['status'] = {'P-CRED': 'PASS'}
    declared = {'intent_versions': copies['intent_versions'], 'retries': retries}
    return declared, values, plan_entries, None


def _incomplete(derived, held):
    """None when governor.derive_inputs gave a risk, an evidence profile and a delegation, else the detail of the refusal
    incomplete. held is what derive_inputs raised, or None: a ValueError gives the detail, any other one is raised again.
    The replay of decision records calls it too (task TASK-167, erratum E1)."""
    if held is not None:
        if isinstance(held, ValueError):
            return 'governor.derive_inputs refused the values: ' + str(held)
        raise held
    missing = []
    if derived['risk'] is None:
        missing.append('the risk cannot be derived')
    if derived['evidence_profile'] is None:
        missing.append('the evidence profile cannot be derived')
    if derived['delegation_in_force'] is None:
        missing.append('the delegation is not a bool')
    if missing:
        return 'governor.derive_inputs gives no decision: ' + '; '.join(missing)
    return None


def eval_inputs(task_id, evaluated_commit, policy_ref, contract, contract_sha256, changed_paths, runs, sources,
                log_payloads, recorder):
    """The inputs of evaluation.evaluate_task and the CI records to append, or the refusal."""
    try:
        error = _argument_error(task_id, evaluated_commit, policy_ref, contract, contract_sha256, changed_paths, runs,
                                sources, log_payloads, recorder)
        if error is not None:
            return _refuse('argument', error)
        declared, values, plan_entries, refusal = _assemble(contract, changed_paths, sources)
        if refusal is not None:
            return _refuse(*refusal)
        derived, held = None, None
        try:
            derived = governor.derive_inputs(_copy(values))
        except Exception as exc:
            held = exc
        typed = []
        if derived is not None and derived['evidence_profile'] is not None:
            typed = [{'dimension': entry['dimension'], 'evidence_type': kind}
                     for entry in derived['evidence_profile'] for kind in entry['evidence_types']
                     if kind in _TYPED]
        made = ci_evidence.ci_evidence(task_id, evaluated_commit, contract_sha256, _copy(declared['intent_versions']),
                                       plan_entries, list(values['changed_paths']), runs, recorder,
                                       **({'typed': typed} if typed else {}))
        if made['refusal'] is not None:
            return _refuse('ci', 'ci_evidence refused: %s: %s' % (made['refusal']['reason'], made['refusal']['detail']))
        fresh, already, clash = _guard(made['records'], log_payloads)
        if clash is not None:
            return _refuse('conflict', 'the log holds another record under the record_id ' + clash)
        detail = _incomplete(derived, held)
        if detail is not None:
            return _refuse('incomplete', detail)
        evidence = {'policy_ref': policy_ref, 'evaluated_commit': evaluated_commit, 'contract_sha256': contract_sha256,
                    'ci': _copy(made['evidence']), 'uncovered': _copy(made['uncovered']),
                    'already_in_log': list(already), 'gaps': []}
        return _answer(declared, values, [_copy(r) for r in fresh], evidence, None)
    except Exception as exc:
        return _refuse('argument', 'an argument could not be read: ' + type(exc).__name__)
