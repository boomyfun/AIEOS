"""The facts builder of the derived-channel check (task TASK-199; DEF-0051; specification 2 section 10 point 11, rules (A) to
(F), as revision 18 states them; decisions D-8379, D-8461, D-8501, D-8521). A pure module: it opens no file, starts no process,
reads no clock, no environment and no network; it imports ``re`` and this package's ci_read, gate_records and records only, and
it never calls the reader of ci_read (only its record id function). Since task TASK-201 the evaluation calls it, with the
log's events and the contract's verification_plan, and gives its facts to the check that decides which records keep their
class; the evaluation passes every record of the task.

``derived_facts(events, task_id, plan)`` returns a mapping with exactly the keys facts and findings. ``events`` is the log's event
envelopes in order, the duplicate lines of records.check_log already left out (the whole log, or the log a replay cuts before the
decision); ``task_id`` is TASK- and digits; ``plan`` is the
contract's verification_plan, a list of mappings with a gate G and digits and a non-empty check (an args key is ignored). ``facts``
holds exactly the thirteen keys that the derived-channel check's check_records reads, each a list; ``findings`` is a list of texts, one for
each ignored record or event and for each unreadable input. A malformed argument gives every list empty and one finding. It never
raises an Exception (an unexpected one is the finding of a malformed argument).

What is taken, each only from envelopes whose task_id is the task:
- approvals: {task, contract_hash} of every task.approved, in order (rule R-A; the check takes the last). A task.approved
  without a contract_hash of 64 lowercase hex digits gives NO approval at all, so that no earlier approval becomes the last one.
- submitted_commits: {task, commit} of every task.submitted. A task.submitted without a commit of 40 lowercase hex digits gives
  NO submitted commit at all (stricter than base_inputs, which also takes 64 digits).
- events: {record_id, task_id} of every event of the record payload types (record.added, violation.detected,
  decision.acceptance, decision.execution), with the envelope's fencing_token copied exactly when the envelope has that key; an
  event whose payload names no record_id is skipped with a finding.
- ci_runs and core_records: from the record.added payloads that carry ci_fetch and whose subject is the task. A record is
  accepted only when records.check_record gives no finding and its record_id equals ci_read.fetch_record_id of the value (the
  checker verifies the form of the id only); any other is ignored with a finding. Every accepted record, read or refused, is
  treated as the core's (core_records; the recorder is not checked). A "read" answer counts only when its run has the event
  push, the path .github/workflows/aieos-checks.yml and the head branch task/<the task>.
- The facts of the counted answers are taken per (run_id, job id), over the union of their steps by step number. A job gives
  nothing at all when its answers differ in the head commit or the job name, when its name is not checks, or when one step
  number has two names or two different non-null conclusions. Then the bindings are judged WHOLE: each
  gate of the plan with every check of its entries, and each of the seven types: build, lint and the keys of
  gate_records._TYPE_STEPS (specification 2 revision 38). A binding whose check has no step names (of a gate or of build or
  lint: gate_records.DEFAULT_CHECK_MAP; of each other type: the one step of _TYPE_STEPS), or one of whose step names is not
  exactly once in the job, or has no success or failure conclusion, gives nothing. Otherwise its result is failure when any
  of its steps failed, else success, and an entry is given ONLY for each of its steps whose conclusion equals that result:
  {task, commit (the head commit), gate (the gate id, or the type), run_id, job_id, step, conclusion}, the ids and the number
  as canonical decimal text. So a pass record
  that names a succeeded step of a failed gate finds no entry and is lowered. This is stricter than specification 2 section 10
  point 11 (E), which speaks of the step.
- held_decisions (task TASK-203; specification 2 revision 20, section 10 point 11): {task, decision_id} for every record.added
  of the task whose payload carries held_decision, is accepted by records.check_record, names the task as its subject and whose
  envelope has no key fencing_token; a record with that key in its envelope is ignored with a finding. A decision_id that more
  than one record.added of the whole log holds in a held_decision value (any task, a tokened or a malformed one among them,
  which is stricter than the specification) gives no entry, with a finding.
- commit_models (task TASK-205; specification 2 revision 21, section 10 point 11 (D)): {commit, model} from the task.submitted
  events of the task: one entry for a commit whose every submission carries the same non-empty requested_model, compensating
  false and an envelope with the key fencing_token; a commit with any submission that lacks one of these, or with two models,
  gives no entry. The model is the one the core asked the runtime for, not proof of the model used.
- acceptances (task TASK-241; specification 2 revision 24, section 10 point 11): the record_id of every record.added of the
  task whose payload carries held_acceptance, is accepted by records.check_record, names the task as its subject and whose
  envelope has no key fencing_token; a record with that key in its envelope is ignored with a finding. A record_id that more
  than one event of the whole log holds as a record (the record payload types, any task, any form) gives no entry, with a
  finding.
- leases, change_requests, baselines, derivations and bound_exceptions: always empty; no supplier exists.

Limits: rule (C) lowers every record whose envelope carries a fencing token, whether or not a lease matches; empty leases lose
only the bound-exception path, and bound_exceptions is empty; no lease supplier is needed for the wiring. An acceptance, like
a held decision, is the statement of whoever wrote it: a writer that presents no lease token is not caught. A held decision is the statement of whoever
wrote it: a writer that presents no lease token is not caught, so the supplier does not stop the implementer from recording a
decision no decision agent made (specification 2 section 10 point 11). The
answer of the reader is the service's statement, and whoever writes the log can write a ci_fetch record (specification 2 section
10 point 11, rule (E)); the record checker does not check the form of the head commit, and the run's status and attempt are not
used (a run run again keeps its run id and gives new job ids, taken as given as specification 7 section 3 takes it). A binding
with an incomplete step gives no entry even for a failed step, so a fail record of such a gate is lowered by the check; the
evaluation keeps the stated class of a fail record (specification 2 revision 18), and the builder does not. A fact of a test type
says only that the step of that type ended with that result: code of the head can make it succeed (DEF-0162), and
one step is the fact of the type alone, for every article that names it: it does not show that a property concerns an invariant.
No fact of one of the seven types shows that its step ran its check: the step of each of them also ends in success in a run of
the task branch whose detect step found no task, and the fetched answer holds no detect line, so such a run gives facts too (DEF-0115);
ci_evidence refuses such a run by its log, this module cannot. The check keeps a
record of a core record id by id alone, so the caller must pass it every record of the task. A record
that makes the builder raise blanks every fact of the task (fail closed). The arguments are plain data as records.check_log
gives them; a subclass whose methods answer differently on each call is outside the reading.
"""
import re

from aieos_bootstrap import ci_read, gate_records, records

FACT_KEYS = ('approvals', 'held_decisions', 'acceptances', 'change_requests', 'baselines', 'submitted_commits', 'leases',
             'events', 'ci_runs', 'derivations', 'commit_models', 'core_records', 'bound_exceptions')
CHECKS_PATH = '.github/workflows/aieos-checks.yml'
CHECKS_JOB = 'checks'
_TASK = re.compile(r'TASK-[0-9]+')
_GATE = re.compile(r'G[0-9]+')
_HASH = re.compile(r'[0-9a-f]{64}')
_COMMIT = re.compile(r'[0-9a-f]{40}')
_TYPES = ('build', 'lint')
_CONCLUSIONS = ('success', 'failure')


def _answer(facts, findings):
    return {'facts': facts, 'findings': findings}


def _empty():
    return {key: [] for key in FACT_KEYS}


def _full(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def _text(value):
    return isinstance(value, str) and value != ''


def _argument_error(events, task_id, plan):
    if not _full(_TASK, task_id):
        return 'task_id is not TASK- followed by digits'
    if not isinstance(events, list):
        return 'events is not a list'
    for event in events:
        if not (isinstance(event, dict) and isinstance(event.get('type'), str) and isinstance(event.get('payload'), dict)):
            return 'an event is not a mapping with a type and a payload mapping'
    if not isinstance(plan, list):
        return 'plan is not a list'
    for entry in plan:
        if not (isinstance(entry, dict) and set(entry) - {'args'} == {'gate', 'check'} and _full(_GATE, entry['gate'])
                and _text(entry['check'])):
            return 'a plan entry is not a mapping of a gate G and digits and a check, with at most args'
    return None


def _all_or_none(mine, kind, key, pattern, findings):
    """[(value)] of payload[key] of every event of type kind, or [] with a finding when any of them lacks its form."""
    out = []
    for event in mine:
        if event['type'] != kind:
            continue
        value = event['payload'].get(key)
        if not _full(pattern, value):
            findings.append('%s: a %s of the task has no %s of the expected form; none is given' % (kind, kind, key))
            return []
        out.append(value)
    return out


def _bindings(plan):
    """[(binding, step names or None)]: each gate of the plan with every step of every check of its entries, then the seven
    types; None when a check of the gate has no step names."""
    order, checks = [], {}
    for entry in plan:
        if entry['gate'] not in checks:
            order.append(entry['gate'])
            checks[entry['gate']] = []
        checks[entry['gate']].append(entry['check'])
    out = []
    for gate in order:
        names = []
        for check in checks[gate]:
            found = gate_records.DEFAULT_CHECK_MAP.get(check)
            if found is None:
                names = None
                break
            names += [n for n in found if n not in names]
        out.append((gate, names))
    out += [(kind, list(gate_records.DEFAULT_CHECK_MAP[kind])) for kind in _TYPES]
    return out + [(kind, [name]) for kind, name in gate_records._TYPE_STEPS.items()]


def _collect(jobs, value, task_id):
    """Add one counted read answer to jobs: {(run_id, job id): {heads, names, steps: {number: (names, conclusions)}}}."""
    run = value['run']
    if (run['event'], run['path'], run['head_branch']) != ('push', CHECKS_PATH, 'task/' + task_id):
        return
    for job in value['jobs']:
        seen = jobs.setdefault((value['run_id'], str(job['id'])), {'heads': set(), 'names': set(), 'steps': {}})
        seen['heads'].add(run['head_sha'])
        seen['names'].add(job['name'])
        for step in job['steps']:
            names, conclusions = seen['steps'].setdefault(step['number'], (set(), set()))
            names.add(step['name'])
            if step['conclusion'] is not None:
                conclusions.add(step['conclusion'])


def _job_entries(key, seen, task_id, bindings):
    """The entries of one job of one run: none for a job whose answers differ or that is not the checks job; each binding
    judged whole (every step name exactly once with success or failure), entries only for the steps with the result."""
    if len(seen['heads']) != 1 or seen['names'] != {CHECKS_JOB}:
        return []
    if any(len(names) != 1 or len(conclusions) > 1 for names, conclusions in seen['steps'].values()):
        return []
    head = next(iter(seen['heads']))
    by_name = {}
    for number in sorted(seen['steps']):
        names, conclusions = seen['steps'][number]
        by_name.setdefault(next(iter(names)), []).append((number, next(iter(conclusions), None)))
    out = []
    for binding, wanted in bindings:
        if not wanted:
            continue
        found = [by_name.get(name, []) for name in wanted]
        if any(len(f) != 1 or f[0][1] not in _CONCLUSIONS for f in found):
            continue
        result = 'failure' if any(f[0][1] == 'failure' for f in found) else 'success'
        for number, conclusion in sorted(f[0] for f in found):
            if conclusion == result:
                out.append({'task': task_id, 'commit': head, 'gate': binding, 'run_id': key[0], 'job_id': key[1],
                            'step': str(number), 'conclusion': conclusion})
    return out


def _held_value_id(event):
    """The decision_id of a record.added whose payload carries a held_decision value with a text id, or None."""
    if event['type'] != 'record.added':
        return None
    value = event['payload'].get('held_decision')
    if isinstance(value, dict) and _text(value.get('decision_id')):
        return value['decision_id']
    return None


def _held(events, task_id, findings):
    """The held_decisions of the task: see the module docstring."""
    counts = {}
    for event in events:
        did = _held_value_id(event)
        if did is not None:
            counts[did] = counts.get(did, 0) + 1
    out = []
    for event in events:
        record = event['payload']
        if event.get('task_id') != task_id or event['type'] != 'record.added' or 'held_decision' not in record:
            continue
        rid = record.get('record_id')
        if records.check_record(record) or record.get('subject') != task_id:
            findings.append('held_decision: record %r is not a well formed record of the task; it is ignored' % rid)
            continue
        if 'fencing_token' in event:
            findings.append('held_decision: record %r carries a fencing token; it is ignored' % rid)
            continue
        did = record['held_decision']['decision_id']
        if counts[did] > 1:
            findings.append('held_decision: the decision_id %r is held more than once in the log; it resolves nothing' % did)
            continue
        out.append({'task': task_id, 'decision_id': did})
    return out


def _acceptances(events, task_id, findings):
    """The acceptances of the task: see the module docstring."""
    counts = {}
    for event in events:
        if event['type'] in records.RECORD_PAYLOAD_TYPES:
            rid = event['payload'].get('record_id')
            if _text(rid):
                counts[rid] = counts.get(rid, 0) + 1
    out = []
    for event in events:
        record = event['payload']
        if event.get('task_id') != task_id or event['type'] != 'record.added' or 'held_acceptance' not in record:
            continue
        rid = record.get('record_id')
        if records.check_record(record) or record.get('subject') != task_id:
            findings.append('held_acceptance: record %r is not a well formed record of the task; it is ignored' % rid)
            continue
        if 'fencing_token' in event:
            findings.append('held_acceptance: record %r carries a fencing token; it is ignored' % rid)
            continue
        if counts[rid] > 1:
            findings.append('held_acceptance: the record_id %r is held more than once in the log; it resolves nothing' % rid)
            continue
        out.append(rid)
    return out


def _commit_models(mine):
    """The commit_models of the task: see the module docstring."""
    named = {}
    for event in mine:
        if event['type'] != 'task.submitted':
            continue
        payload = event['payload']
        commit = payload.get('commit')
        if not (isinstance(commit, str) and _COMMIT.fullmatch(commit)):
            continue
        model = payload.get('requested_model')
        if not (_text(model) and payload.get('compensating') is False and 'fencing_token' in event):
            model = None
        named.setdefault(commit, set()).add(model)
    return [{'commit': commit, 'model': next(iter(models))} for commit, models in sorted(named.items())
            if len(models) == 1 and None not in models]


def _build(events, task_id, plan):
    facts, findings = _empty(), []
    mine = [e for e in events if e.get('task_id') == task_id]
    facts['approvals'] = [{'task': task_id, 'contract_hash': v}
                          for v in _all_or_none(mine, 'task.approved', 'contract_hash', _HASH, findings)]
    facts['submitted_commits'] = [{'task': task_id, 'commit': v}
                                  for v in _all_or_none(mine, 'task.submitted', 'commit', _COMMIT, findings)]
    facts['held_decisions'] = _held(events, task_id, findings)
    facts['acceptances'] = _acceptances(events, task_id, findings)
    facts['commit_models'] = _commit_models(mine)
    jobs = {}
    for event in mine:
        if event['type'] not in records.RECORD_PAYLOAD_TYPES:
            continue
        record = event['payload']
        rid = record.get('record_id')
        if not _text(rid):
            findings.append('events: a %s of the task names no record_id; it is skipped' % event['type'])
            continue
        envelope = {'record_id': rid, 'task_id': task_id}
        if 'fencing_token' in event:
            envelope['fencing_token'] = event['fencing_token']
        facts['events'].append(envelope)
        if event['type'] != 'record.added' or 'ci_fetch' not in record or record.get('subject') != task_id:
            continue
        if records.check_record(record):
            findings.append('ci_fetch: record %r is not well formed; it is ignored' % rid)
            continue
        value = record['ci_fetch']
        if ci_read.fetch_record_id(value) != rid:
            findings.append('ci_fetch: record %r does not carry the digest of its value; it is ignored' % rid)
            continue
        if rid not in facts['core_records']:
            facts['core_records'].append(rid)
        if value['result'] == 'read':
            _collect(jobs, value, task_id)
    bindings = _bindings(plan)
    for key, seen in jobs.items():
        for entry in _job_entries(key, seen, task_id, bindings):
            if entry not in facts['ci_runs']:
                facts['ci_runs'].append(entry)
    return _answer(facts, findings)


def derived_facts(events, task_id, plan):
    """The facts of the derived-channel check for one task, from the log's events and the contract's plan."""
    try:
        error = _argument_error(events, task_id, plan)
        if error is not None:
            return _answer(_empty(), ['argument: ' + error])
        return _build(events, task_id, plan)
    except Exception as exc:
        return _answer(_empty(), ['argument: an argument could not be read: ' + type(exc).__name__])
