"""The reader of deferred items (tasks TASK-246 and TASK-248; specification 2 revision 28, section 6.2; specification 7
section 3; working record DEF-0158). One pure function over the events of a log. It reads no file, writes nothing and
appends nothing."""

from aieos_bootstrap import records

# The classes whose pass record can be the evidence that closes an item.
EVIDENCE_SOURCES = ('deterministic_tool_local', 'deterministic_tool_external_ci')
COUNTS = ('opened', 'closed', 'dropped', 'accepted_limits', 'open', 'open_blocking', 'blocking_dropped')


def _evidence_holds(proof, commit):
    """Whether the records of one record_id, as (event type, record) pairs, are the evidence of a closing at commit."""
    if len(proof) != 1:
        return False
    kind, record = proof[0]
    return (kind == 'record.added' and not records.check_record(record) and record.get('outcome') == 'pass'
            and record.get('commit') == commit and record['source_class'] in EVIDENCE_SOURCES)


def read_items(events):
    """The deferred items of a log. ``events`` are the log's events as mappings, in log order. An event whose event_id
    is a string that an earlier one has is passed over, with no finding; an event whose event_id is not a string, or
    that has none, is read. Returns a dict with three keys:

    items: item id to {'state': 'open', 'accepted_limit', 'closed' or 'dropped', 'opening': the deferred_item value of
    the record that opened it}. counts: the numbers of COUNTS: accepted_limits counts the accepted limits, which no
    other number counts. findings: a list of strings, one for each record that carries the key deferred_item and
    changes nothing.

    A record counts toward an item only when it is added by record.added, its event has no key fencing_token and the
    record checker finds nothing in it. The first opening of an id counts. The first drop, or the first closing whose
    evidence holds, after an opening as an item ends it. The evidence of a closing holds when exactly one event of the
    whole log of a record type has a record whose record_id is the string it names, that event is record.added, the
    record checker finds nothing in that record, and it has outcome pass, the closing record's commit and a class of
    EVIDENCE_SOURCES. The evidence's event may have a fencing token, so a task's own tool record can close an item. The
    class is its writer's statement, and whether the evidence concerns the item is not looked at."""
    seen, unique = set(), []
    for event in events:
        key = event.get('event_id')
        if isinstance(key, str):
            if key in seen:
                continue
            seen.add(key)
        unique.append(event)
    held = {}
    for event in unique:
        kind, payload = event.get('type'), event.get('payload')
        if isinstance(kind, str) and kind in records.RECORD_PAYLOAD_TYPES and isinstance(payload, dict):
            if isinstance(payload.get('record_id'), str):
                held.setdefault(payload['record_id'], []).append((kind, payload))

    items, findings = {}, []
    for number, event in enumerate(unique, 1):
        record = event.get('payload')
        if not (isinstance(record, dict) and 'deferred_item' in record):
            continue
        where = 'event %d, record_id %r' % (number, record.get('record_id'))
        if event.get('type') != 'record.added':
            findings.append('%s: not added by record.added' % where)
            continue
        if 'fencing_token' in event:
            findings.append('%s: its event has a fencing token' % where)
            continue
        if records.check_record(record):
            findings.append('%s: the record checker refuses it' % where)
            continue
        item, value = record['subject'], record['deferred_item']
        action = value['action']
        known = items.get(item)
        if action in ('opened', 'accepted_limit'):
            if known is not None:
                findings.append('%s: %s has an opening already' % (where, item))
                continue
            items[item] = {'state': 'open' if action == 'opened' else 'accepted_limit', 'opening': dict(value)}
            continue
        if known is None or known['state'] != 'open':
            findings.append('%s: %s is not an open item' % (where, item))
            continue
        if action == 'closed' and not _evidence_holds(held.get(value['evidence'], []), record['commit']):
            findings.append('%s: the evidence of the closing of %s does not hold' % (where, item))
            continue
        known['state'] = action

    counts = dict.fromkeys(COUNTS, 0)
    for entry in items.values():
        state = entry['state']
        if state == 'accepted_limit':
            counts['accepted_limits'] += 1
            continue
        blocking = entry['opening']['blocks_release']
        counts['opened'] += 1
        counts[state] += 1
        if blocking and state == 'open':
            counts['open_blocking'] += 1
        if blocking and state == 'dropped':
            counts['blocking_dropped'] += 1
    return {'items': items, 'counts': counts, 'findings': findings}
