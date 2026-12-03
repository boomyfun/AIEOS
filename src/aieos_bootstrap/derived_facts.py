"""The facts builder of the derived-channel check (task TASK-199; DEF-0051; specification 2 section 10 point 11, rules (A) to
(F), as revision 18 states them; decisions D-8379, D-8461, D-8501, D-8521). A pure module: it opens no file, starts no process,
reads no clock, no environment and no network; it imports ``re`` and this package's ci_read, gate_records and records only, and
it never calls the reader of ci_read (only its record id function). It is NOT wired: no module calls it, no record counts
differently because of it (TASK-200 wires it with the derived-channel check). Its name is not written in this module: a test of
that check requires that no module names it before the wiring.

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
  gate of the plan with every check of its entries, and build and lint. A binding whose check has no
  step names (gate_records.DEFAULT_CHECK_MAP), or one of whose step names is not exactly once in the job, or has no success or
  failure conclusion, gives nothing. Otherwise its result is failure when any of its steps failed, else success, and an entry
  is given ONLY for each of its steps whose conclusion equals that result: {task, commit (the head commit), gate (the gate
  id, or build, or lint), run_id, job_id, step, conclusion}, the ids and the number as canonical decimal text. So a pass record
  that names a succeeded step of a failed gate finds no entry and is lowered. This is stricter than specification 2 section 10
  point 11 (E), which speaks of the step (a sentence there goes with the wiring's specification revision).
- leases, held_decisions, acceptances, change_requests, baselines, derivations, commit_models and bound_exceptions: always
  empty; no supplier exists.

Limits: rule (C) lowers every record whose envelope carries a fencing token, whether or not a lease matches; empty leases lose
only the bound-exception path, and bound_exceptions is empty; no lease supplier is needed for the wiring. Review and delegated
records whose support is a decision_ref or an acceptance binding are lowered (held_decisions and acceptances are empty). The
answer of the reader is the service's statement, and whoever writes the log can write a ci_fetch record (specification 2 section
10 point 11, rule (E)); the record checker does not check the form of the head commit, and the run's status and attempt are not
used (a run run again keeps its run id and gives new job ids, taken as given as specification 7 section 3 takes it). A binding
with an incomplete step gives no entry even for a failed step, so a fail record of such a gate is lowered here; the wiring keeps
the stated class of a fail record (specification 2 revision 18), and the builder does not. The check keeps a record of a core record id by id alone, so the caller must pass it every record of the task. A record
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
    """[(binding, step names or None)]: each gate of the plan with every step of every check of its entries, then build and
    lint; None when a check of the gate has no step names."""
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
    return out + [(kind, list(gate_records.DEFAULT_CHECK_MAP[kind])) for kind in _TYPES]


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


def _build(events, task_id, plan):
    facts, findings = _empty(), []
    mine = [e for e in events if e.get('task_id') == task_id]
    facts['approvals'] = [{'task': task_id, 'contract_hash': v}
                          for v in _all_or_none(mine, 'task.approved', 'contract_hash', _HASH, findings)]
    facts['submitted_commits'] = [{'task': task_id, 'commit': v}
                                  for v in _all_or_none(mine, 'task.submitted', 'commit', _COMMIT, findings)]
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
