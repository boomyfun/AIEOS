"""The re-verify scheduler of gov-AIEOS (task TASK-321; specification 4 revision 7, section 7 item 5; DEF-0030).

``due(log, values)`` is one pure function over the event log bytes and the values that the stale-evidence trigger
gave reconcile (the key "values" of stale_trigger.run_trigger's answer, whose "tasks" maps a task id to its facts,
among them intent_current, the current intent versions). It returns {task id: {"due": [...], "failed": [...]}} for
each DONE task that has a due entry or a failed answer, the tasks in sorted order. The contract's D1 names the
second argument intent_current; it is the values mapping, since the current versions are kept per task there.

DONE is read as reconcile reads it (reconcile._done_tasks): the last task.done event of the task names a decision
record, and the last decision.acceptance event of the task with that record_id accepts (_accepts, a copy of
reconcile.accepts that a test binds to it: this module cannot import reconcile, which imports gitread and writer).
reconcile's further check of an evaluated_commit is not repeated: reconcile appends an evidence.stale event only for
a task that passed it.

Due: every record id that an evidence.stale event of a DONE task lists is due until a record answers it; when two
events list the same id, the later one counts. A due entry is {record_id, reason, event_id, evidence_type, gate},
the last two only where the stale record (the first record.added of the task with that record_id) has them as texts.

Answered: a due id is answered by a record.added event of the same task, later in the log than the latest
evidence.stale event that lists the id, whose payload meets all of: refers_to is the id; commit is a text for which
stale._event_id(task, commit, the event's reason) equals the event's own event_id, so that the commit is the
event's trigger commit and no Git read is needed; intent_versions is a non-empty mapping whose every entry equals
the current version in values["tasks"][task]["intent_current"] (a task with no current versions there answers
nothing); source_class is a text other than agent_declared; outcome is pass, fail or blocking. When several records
answer, the last one counts. An answer whose outcome is fail or blocking ends "due" and is listed in "failed" as
{record_id, refers_to}. An answer is itself a record of the task: a later evidence.stale event that lists it makes
it due in its turn.

An event whose event_id repeats an earlier one is left out whatever its content: the first one counts, and the
repeat is not compared with it. reconcile's log check (records.check_log, records.py :832-:838) ignores only an
identical repeat and refuses a log that holds a repeat with other content. launcher.start calls due after the
stale-evidence trigger (step 4a of launcher.py); that check is made by start's default trigger, through reconcile,
and by start's default recover, and each covers only the bytes it read, not lines appended after that read. Step 4
reads the log again. A caller that calls due on its own gets the first event. An event whose task_id is not a text
is left out too. It raises ValueError for a log that is not bytes or holds a line that is not a JSON event, and
for values that is not a mapping with a mapping "tasks"; its one caller (launcher.start) keeps one line and goes
on. It reads no file, no clock and no environment, starts no process, appends nothing and returns no state and no
event (INV-001 to INV-004).
"""
import json

from aieos_bootstrap import stale

OUTCOMES = ('pass', 'fail', 'blocking')


def _accepts(record):
    """reconcile.accepts (TASK-131 AC1), copied: ACCEPT, or NEEDS_REVIEW with next_task_state ACCEPTED and an
    approval_record that is a text with a non-space character; any other value gives False."""
    if not isinstance(record, dict):
        return False
    decision = record.get('decision')
    if decision == 'ACCEPT':
        return True
    approval = record.get('approval_record')
    return (decision == 'NEEDS_REVIEW' and record.get('next_task_state') == 'ACCEPTED'
            and isinstance(approval, str) and approval.strip() != '')


def _events(log):
    """The log's events in order, each event_id once; a ValueError for a log out of form."""
    if not isinstance(log, bytes):
        raise ValueError('log is not bytes')
    events, seen = [], set()
    for number, line in enumerate(log.split(b'\n'), 1):
        if line.strip() == b'':
            continue
        try:
            event = json.loads(line.decode('utf-8'))
        except ValueError as exc:
            raise ValueError('log line %d is not JSON' % number) from exc
        if not (isinstance(event, dict) and isinstance(event.get('type'), str)
                and isinstance(event.get('payload'), dict)):
            raise ValueError('log line %d is not an event' % number)
        event_id = event.get('event_id')
        if isinstance(event_id, str):
            if event_id in seen:
                continue
            seen.add(event_id)
        events.append(event)
    return events


def _done(events):
    """The DONE tasks: the last task.done of the task names a decision record, and the last decision.acceptance of
    the task with that record_id accepts."""
    named, decided = {}, {}
    for e in events:
        task, payload = e.get('task_id'), e['payload']
        if not isinstance(task, str):
            continue
        if e['type'] == 'task.done':
            named[task] = payload.get('decision_record')
        elif e['type'] == 'decision.acceptance' and isinstance(payload.get('record_id'), str):
            decided[(task, payload['record_id'])] = payload
    return {task for task, record_id in named.items()
            if isinstance(record_id, str) and _accepts(decided.get((task, record_id)))}


def _answers(payload, record_id, event, task, current):
    """Whether a record.added payload of the task answers the due id record_id of the evidence.stale event."""
    if payload.get('refers_to') != record_id or not isinstance(payload.get('record_id'), str):
        return False
    commit = payload.get('commit')
    if not isinstance(commit, str):
        return False
    if stale._event_id(task, commit, event['payload']['reason']) != event.get('event_id'):
        return False
    versions = payload.get('intent_versions')
    if not (isinstance(versions, dict) and versions
            and all(k in current and current[k] == v for k, v in versions.items())):
        return False
    source = payload.get('source_class')
    if not (isinstance(source, str) and source != 'agent_declared'):
        return False
    return payload.get('outcome') in OUTCOMES


def due(log, values):
    """The due entries and the failed answers of the DONE tasks (TASK-321 AC1 to AC3); see the module text."""
    events = _events(log)
    if not (isinstance(values, dict) and isinstance(values.get('tasks'), dict)):
        raise ValueError('values is not a mapping with a mapping tasks')
    done = _done(events)
    latest, first, added = {}, {}, {}
    for index, e in enumerate(events):
        task = e.get('task_id')
        if not isinstance(task, str) or task not in done:
            continue
        payload = e['payload']
        if e['type'] == 'evidence.stale':
            listed, reason = payload.get('records'), payload.get('reason')
            if isinstance(listed, list) and isinstance(reason, str):
                for record_id in listed:
                    if isinstance(record_id, str):
                        latest[(task, record_id)] = (index, e)
        elif e['type'] == 'record.added':
            added.setdefault(task, []).append((index, payload))
            if isinstance(payload.get('record_id'), str):
                first.setdefault((task, payload['record_id']), payload)
    out = {}
    for task, record_id in sorted(latest):
        index, event = latest[(task, record_id)]
        facts = values['tasks'].get(task)
        current = facts.get('intent_current') if isinstance(facts, dict) else None
        current = current if isinstance(current, dict) else {}
        answer = None
        for at, payload in added.get(task, []):
            if at > index and _answers(payload, record_id, event, task, current):
                answer = payload
        if answer is None:
            item = {'record_id': record_id, 'reason': event['payload']['reason'],
                    'event_id': event.get('event_id')}
            for key in ('evidence_type', 'gate'):
                value = first.get((task, record_id), {}).get(key)
                if isinstance(value, str):
                    item[key] = value
            out.setdefault(task, {'due': [], 'failed': []})['due'].append(item)
        elif answer['outcome'] != 'pass':
            out.setdefault(task, {'due': [], 'failed': []})['failed'].append(
                {'record_id': answer['record_id'], 'refers_to': record_id})
    for entry in out.values():
        entry['failed'].sort(key=lambda f: (f['record_id'], f['refers_to']))
    return {task: out[task] for task in sorted(out)}
