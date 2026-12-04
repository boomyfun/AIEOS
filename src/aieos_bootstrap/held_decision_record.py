"""The recorder of held decisions (task TASK-204; DEF-0171; specification 2 revision 20, section 6.2 and section 10 point 11;
specification 7 revision 20, section 3). It imports the standard library (hashlib) and this package's records and writer
only; it starts no process, reads no clock and no environment and makes no network call.

``record(root, task_id, decision_id, data, model, session, line, now, read_log=None, append=None)`` holds one decision of
the decision agent for a task: it appends one record.added event whose payload is the held_decision record of specification 2
section 6.2, with the SHA-256 of ``data`` as file_sha256. It returns a mapping with exactly the keys of RESULT_KEYS:
result ``done`` or ``refused``; reason (None, or log, repeated, form or append); findings (texts); record_id; event_id. It
refuses: a log that cannot be read as bytes or has a finding (reason log); a decision_id that a record.added of the log
already holds in a held_decision value, of any task (reason repeated; broader than the specification's "held_decision
record", as the facts builder counts it); a payload the record checker refuses (reason form); and an append the writer does
not do, a log changed since it was read among them (reason append). It appends with no fencing token, with
expected_log_sha256 of the log read (so a project without a local store is refused), under an event id derived from the
record id, and it changes no task state.

Limits: the digest shows only the bytes given, not that a decision agent made them; model, session and line are the
caller's statements; a writer that presents no lease token is not caught, so this recorder does not stop the implementer
from recording a decision no decision agent made. The caller refuses a run inside a runtime.
"""
import hashlib

from aieos_bootstrap import records
from aieos_bootstrap import writer

RECORDER = 'aieos cli decision record'
RESULT_KEYS = ('result', 'reason', 'findings', 'record_id', 'event_id')


def _answer(result, reason=None, findings=(), record_id=None, event_id=None):
    return {'result': result, 'reason': reason, 'findings': [str(f) for f in findings], 'record_id': record_id,
            'event_id': event_id}


def _held(report, decision_id):
    for line in report.lines:
        if line.duplicate_of is not None or line.event.get('type') != 'record.added':
            continue
        value = line.event['payload'].get('held_decision')
        if isinstance(value, dict) and value.get('decision_id') == decision_id:
            return True
    return False


def record(root, task_id, decision_id, data, model, session, line, now, read_log=None, append=None):
    """Hold one decision for ``task_id``; see the module docstring."""
    read_log = writer.read_log if read_log is None else read_log
    append = writer.append_event if append is None else append
    log = read_log(root)
    if not isinstance(log, bytes):
        return _answer('refused', 'log', ['log: read_log gave %s, not bytes' % type(log).__name__])
    report = records.check_log(log)
    found = ['log: line %d: %s' % (n, f) for n, f in report.findings()]
    if found:
        return _answer('refused', 'log', found)
    if _held(report, decision_id):
        return _answer('refused', 'repeated', ['repeated: the log already holds the decision_id %r' % decision_id])
    digest = hashlib.sha256(data).hexdigest()
    record_id = 'held-decision-%s-%s' % (decision_id, digest)
    payload = {'record_id': record_id, 'fact_kind': 'observation', 'source_class': 'deterministic_tool_local',
               'recorder': RECORDER, 'subject': task_id, 'evidence_type': records.HELD_DECISION_TYPE,
               'held_decision': {'decision_id': decision_id, 'file_sha256': digest, 'model': model, 'session': session,
                                 'line': line}}
    problems = records.check_record(payload)
    if problems:
        return _answer('refused', 'form', problems)
    event_id = hashlib.sha256('\n'.join(('held-decision-event', record_id)).encode('utf-8')).hexdigest()
    got = append(root, 'record.added', payload, event_id, now, RECORDER, task_id=task_id,
                 expected_log_sha256=hashlib.sha256(log).hexdigest())
    if not isinstance(got, writer.WriteResult):
        return _answer('refused', 'append', ['append: the answer is not a WriteResult'], record_id, event_id)
    if got.result != 'appended':
        said = got.result if got.reason is None else '%s %s' % (got.result, got.reason)
        return _answer('refused', 'append', ['append: ' + said] + list(got.findings), record_id, event_id)
    return _answer('done', record_id=record_id, event_id=event_id)
