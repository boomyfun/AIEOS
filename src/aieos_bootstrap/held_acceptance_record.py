"""The recorder of delegated acceptances (task TASK-242; DEF-0176; specification 7 revision 24, section 3, `aieos accept`;
specification 2 revision 24, section 6.2 and section 10 point 11). It imports the standard library (hashlib, re) and this
package's base_inputs, deferred_touch, derived_facts, gitread, launcher, records and writer only; it reads no clock
and no environment and makes no network call; its only processes are the Git reads of the head and of the contract.

``record(root, task_id, decision_id, now, read=None, read_log=None, append=None, contract_at=None, open_items=())``
records, on the caller's word, an acceptance by the decision agent of a task that is in IN_REVIEW: it appends one
record.added event whose payload is the held_acceptance record of specification 2 section 6.2. It returns a mapping with
exactly the keys of RESULT_KEYS: result ``done`` or ``refused``; reason (None, or head, contract, log, state,
owner_kept_act, decision, repeated, touch, open_items, form or append); findings (texts); record_id; event_id.

The task's state is read from the log by this module's own code, over the events of the task after its last
task.approved. It refuses wherever the evaluation's reading of the state refuses, a task.* event other than
task.submitted among those events included, and refuses more: the last decision.acceptance there must follow
the last task.submitted, hold a decision and itself give next_task_state IN_REVIEW, and no violation.detected
or record.added with outcome blocking of the task may follow it. The content hash
and the commit of the record are that decision's task_content_hash and evaluated_commit. The contract is read at HEAD and its
SHA-256 must be the contract_hash of that task.approved; its owner_kept_act must be false. decision_id must resolve for the
task as the supplier of held decisions resolves it. A record id that a record of the log already holds is refused. It appends
with no fencing token, with expected_log_sha256 of the log read, under an event id derived from the record id, and it changes
no task state.

The question at acceptance (task TASK-370; DM A83; specification 7 revision 32 section 3): ``open_items`` is a sequence of
(item id, reason) pairs, the caller's --open arguments. After the refusals above, the open deferred items of the log read
that the approved contract's write_set.paths touch (deferred_touch.touched) must be exactly the items named, each once;
else the refusal is open_items, with one finding for each item that is wrong. When the touch raises, the refusal is touch.
With at least one touched item the value of held_acceptance also holds open_items, each item's id with its reason; with
none the record is as it was. The reason is not part of the record id.

Limits: the command cannot know what the named decision decided: any held decision of the task resolves it. The record is the
caller's statement; a writer that presents no lease token is not caught, so this recorder does not stop the implementer from
recording an acceptance no decision agent gave. Whether the change weakens evidence is derived by the evaluation, not here.
The caller refuses a run inside a runtime. The reasons are the caller's statement and nothing checks them; the items are
those of the log at the call, one opened after the task's base included; what deferred_touch says of paths stands; and the
evaluation does not ask for the key, so a writer that does not use this recorder can leave it out.
"""
import hashlib
import re

from aieos_bootstrap import base_inputs
from aieos_bootstrap import deferred_touch
from aieos_bootstrap import derived_facts
from aieos_bootstrap import gitread
from aieos_bootstrap import launcher
from aieos_bootstrap import records
from aieos_bootstrap import writer

RECORDER = 'decided by: decision agent (A41, A51), decision %s, through aieos cli accept'
RESULT_KEYS = ('result', 'reason', 'findings', 'record_id', 'event_id')
_HASH = re.compile(r'[0-9a-f]{64}')
_COMMIT = re.compile(r'[0-9a-f]{40}|[0-9a-f]{64}')


class _Stop(Exception):
    def __init__(self, reason, findings):
        Exception.__init__(self, reason)
        self.reason = reason
        self.findings = [str(f) for f in findings]


def _answer(result, reason=None, findings=(), record_id=None, event_id=None):
    return {'result': result, 'reason': reason, 'findings': [str(f) for f in findings], 'record_id': record_id,
            'event_id': event_id}


def _events(log):
    if not isinstance(log, bytes):
        raise _Stop('log', ['log: read_log gave %s, not bytes' % type(log).__name__])
    report = records.check_log(log)
    found = ['log: line %d: %s' % (n, f) for n, f in report.findings()]
    if found:
        raise _Stop('log', found)
    return [line.event for line in report.lines if line.duplicate_of is None]


def _full(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def _state(events, task_id):
    """(the contract_hash of the last task.approved, the task_content_hash and the evaluated_commit of the decision that
    holds the task in IN_REVIEW); see the module docstring."""
    mine = [e for e in events if e.get('task_id') == task_id]
    approved = [i for i, e in enumerate(mine) if e['type'] == 'task.approved']
    if not approved:
        raise _Stop('state', ['state: the log holds no task.approved of %s' % task_id])
    after = mine[approved[-1] + 1:]
    for e in after:
        if e['type'].startswith('task.') and e['type'] != 'task.submitted':
            raise _Stop('state', ['state: a %s of %s follows its last approval' % (e['type'], task_id)])
    submitted = [i for i, e in enumerate(after) if e['type'] == 'task.submitted']
    decided = [i for i, e in enumerate(after) if e['type'] == 'decision.acceptance']
    if not submitted or not decided or decided[-1] < submitted[-1]:
        raise _Stop('state', ['state: no acceptance decision of %s follows its last submission' % task_id])
    decision = after[decided[-1]]['payload']
    digest, commit = decision.get('task_content_hash'), decision.get('evaluated_commit')
    if (decision.get('decision') is None or decision.get('next_task_state') != 'IN_REVIEW'
            or not _full(_HASH, digest) or not _full(_COMMIT, commit)):
        raise _Stop('state', ['state: the last acceptance decision of %s does not hold it in IN_REVIEW' % task_id])
    for e in after[decided[-1] + 1:]:
        if (e['type'].startswith('task.') or e['type'] == 'violation.detected'
                or (e['type'] == 'record.added' and e['payload'].get('outcome') == 'blocking')):
            raise _Stop('state', ['state: a %s of %s follows its last acceptance decision' % (e['type'], task_id)])
    return mine[approved[-1]]['payload']['contract_hash'], digest, commit


def _contract(read, root, task_id, contract_at, approved_hash):
    head, found = launcher._head(read, root)
    if found is not None:
        raise _Stop('head', found)
    answer = contract_at(root, head, task_id)
    if not (type(answer) is tuple and len(answer) == 2):
        raise _Stop('contract', ['contract: contract_at gave an answer out of form'])
    value, found = answer
    if value is None or found is not None:
        raise _Stop('contract', ['contract: %s' % f for f in (found or ['contract_at gave no value'])])
    if not (type(value) is tuple and len(value) == 2 and type(value[0]) is dict):
        raise _Stop('contract', ['contract: contract_at gave an answer out of form'])
    contract, contract_hash = value
    if contract_hash != approved_hash:
        raise _Stop('contract', ['contract: the contract at HEAD is not the approved one'])
    return contract


def _reasons(events, contract, given):
    """The reasons by item id, {} when the task touches no open item; see the module docstring."""
    write_set = contract.get('write_set')
    patterns = write_set.get('paths') if isinstance(write_set, dict) else None
    try:
        touched = [item['id'] for item in deferred_touch.touched(events, patterns)]
    except ValueError as exc:
        raise _Stop('touch', ['touch: %s' % exc])
    named = [item for item, _ in given]
    found = ['open_items: the task touches the open item %s; close it, or say why it stays open: --open %s=<reason>'
             % (item, item) for item in touched if item not in named]
    for item in dict.fromkeys(named):
        if item not in touched:
            found.append('open_items: %s is not an open item that the task touches' % item)
        if named.count(item) > 1:
            found.append('open_items: %s is named %d times' % (item, named.count(item)))
    if found:
        raise _Stop('open_items', found)
    return dict(given)


def record(root, task_id, decision_id, now, read=None, read_log=None, append=None, contract_at=None, open_items=()):
    """Record the delegated acceptance of ``task_id`` that rests on ``decision_id``; see the module docstring."""
    read = gitread.run if read is None else read
    read_log = writer.read_log if read_log is None else read_log
    append = writer.append_event if append is None else append
    contract_at = base_inputs.contract_at if contract_at is None else contract_at
    record_id = event_id = None
    try:
        log = read_log(root)
        events = _events(log)
        approved_hash, digest, commit = _state(events, task_id)
        contract = _contract(read, root, task_id, contract_at, approved_hash)
        if contract.get('owner_kept_act') != 'false':
            raise _Stop('owner_kept_act', ['owner_kept_act: a delegated acceptance of a task whose owner_kept_act is set '
                                           'is refused'])
        held = derived_facts.derived_facts(events, task_id, [])['facts']['held_decisions']
        if {'task': task_id, 'decision_id': decision_id} not in held:
            raise _Stop('decision', ['decision: %r is not a decision the log holds for %s' % (decision_id, task_id)])
        record_id = 'held-acceptance-%s-%s' % (digest, decision_id)
        if any(e['type'] in records.RECORD_PAYLOAD_TYPES and e['payload'].get('record_id') == record_id for e in events):
            raise _Stop('repeated', ['repeated: the log already holds the record %s' % record_id])
        reasons = _reasons(events, contract, open_items)
        value = {'task_content_hash': digest}
        if reasons:
            value['open_items'] = reasons
        recorder = RECORDER % decision_id
        payload = {'record_id': record_id, 'fact_kind': 'authority', 'source_class': 'decision_agent',
                   'recorder': recorder, 'subject': task_id, 'approval_binding': {'kind': 'acceptance', 'hash': digest},
                   'decision_ref': decision_id, 'commit': commit, 'held_acceptance': value}
        problems = records.check_record(payload)
        if problems:
            raise _Stop('form', problems)
        event_id = hashlib.sha256('\n'.join(('held-acceptance-event', record_id)).encode('utf-8')).hexdigest()
        got = append(root, 'record.added', payload, event_id, now, recorder, task_id=task_id,
                     expected_log_sha256=hashlib.sha256(log).hexdigest())
        if not isinstance(got, writer.WriteResult):
            raise _Stop('append', ['append: the answer is not a WriteResult'])
        if got.result != 'appended':
            said = got.result if got.reason is None else '%s %s' % (got.result, got.reason)
            raise _Stop('append', ['append: ' + said] + list(got.findings))
    except _Stop as stop:
        return _answer('refused', stop.reason, stop.findings, record_id, event_id)
    return _answer('done', record_id=record_id, event_id=event_id)
