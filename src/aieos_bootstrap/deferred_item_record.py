"""The recorder of deferred items (task TASK-252; DEF-0158; specification 2 revision 28, section 6.2; specification 7
revision 26, section 3). It imports the standard library (hashlib) and this package's deferred_items, records and writer
only; it starts no process, reads no clock and no environment and makes no network call.

``record(root, item, value, now, commit=None, read_log=None, append=None)`` appends one deferred_item record for the
item id ``item``: ``value`` is the value of the key deferred_item (its action is opened, accepted_limit, closed or
dropped) and ``commit`` is given for a closing only. It returns a mapping with exactly the keys of RESULT_KEYS: result
``done`` or ``refused``; reason (None, or log, form, repeated, state or append); findings (texts); record_id; event_id.
It refuses: a log that cannot be read as bytes or has a record-checker finding (reason log); a record the record checker
refuses, a missing field or a wrong item id among them (reason form); a record_id that any record of the log already
holds (reason repeated); a record that the reader of deferred items would not act on, so a drop or a closing of an item
that is not open and a closing whose evidence does not hold (reason state); and an append the writer does not do, a log
changed since it was read among them (reason append). It appends with no task id and no fencing token, with
expected_log_sha256 of the log read (so a project without a local store is refused), under an event id derived from the
record id; it changes no task state.

Limits: the content is the caller's statement, blocks_release among it; a writer of the log can write any of these
records without this recorder. The caller refuses a run inside a runtime.
"""
import hashlib

from aieos_bootstrap import deferred_items
from aieos_bootstrap import records
from aieos_bootstrap import writer

RECORDER = 'aieos cli defer'
RESULT_KEYS = ('result', 'reason', 'findings', 'record_id', 'event_id')
# The state the reader gives an item after a record of each action.
STATES = {'opened': 'open', 'accepted_limit': 'accepted_limit', 'closed': 'closed', 'dropped': 'dropped'}


def _answer(result, reason=None, findings=(), record_id=None, event_id=None):
    return {'result': result, 'reason': reason, 'findings': [str(f) for f in findings], 'record_id': record_id,
            'event_id': event_id}


def record(root, item, value, now, commit=None, read_log=None, append=None):
    """Append one deferred_item record; see the module docstring."""
    read_log = writer.read_log if read_log is None else read_log
    append = writer.append_event if append is None else append
    log = read_log(root)
    if not isinstance(log, bytes):
        return _answer('refused', 'log', ['log: read_log gave %s, not bytes' % type(log).__name__])
    report = records.check_log(log)
    found = ['log: line %d: %s' % (n, f) for n, f in report.findings()]
    if found:
        return _answer('refused', 'log', found)
    action = value.get('action') if isinstance(value, dict) else None
    record_id = 'deferred-%s-%s' % (item, 'ended' if action in ('closed', 'dropped') else 'opened')
    payload = {'record_id': record_id, 'fact_kind': 'claim', 'source_class': 'agent_declared', 'recorder': RECORDER,
               'subject': item, 'deferred_item': value}
    if commit is not None:
        payload['commit'] = commit
    problems = records.check_record(payload)
    if problems:
        return _answer('refused', 'form', problems)
    events = [line.event for line in report.lines]
    if any(isinstance(e.get('payload'), dict) and e['payload'].get('record_id') == record_id for e in events):
        words = 'repeated: the log already holds the record_id %r' % record_id
        return _answer('refused', 'repeated', [words], record_id)
    event_id = hashlib.sha256('\n'.join(('deferred-item-event', record_id)).encode('utf-8')).hexdigest()
    would_be = events + [{'event_id': event_id, 'type': 'record.added', 'payload': payload}]
    after = deferred_items.read_items(would_be)['items'].get(item)
    if after is None or after['state'] != STATES[action]:
        words = 'state: the record would change nothing: %s is not in a state that takes the action %s' % (item, action)
        return _answer('refused', 'state', [words], record_id, event_id)
    got = append(root, 'record.added', payload, event_id, now, RECORDER,
                 expected_log_sha256=hashlib.sha256(log).hexdigest())
    if not isinstance(got, writer.WriteResult):
        return _answer('refused', 'append', ['append: the answer is not a WriteResult'], record_id, event_id)
    if got.result != 'appended':
        said = got.result if got.reason is None else '%s %s' % (got.result, got.reason)
        return _answer('refused', 'append', ['append: ' + said] + list(got.findings), record_id, event_id)
    return _answer('done', record_id=record_id, event_id=event_id)
