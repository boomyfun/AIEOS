"""The reader of deferred items (task TASK-246; specification 2 revision 27, section 6.2; specification 7 section 3;
working record DEF-0158). One pure function over the events of a log. It reads no file, writes nothing and appends
nothing."""

from aieos_bootstrap import records

# The classes whose pass record can be the evidence that closes an item.
EVIDENCE_SOURCES = ('deterministic_tool_local', 'deterministic_tool_external_ci')
COUNTS = ('opened', 'closed', 'dropped', 'accepted_limits', 'open', 'open_blocking', 'blocking_dropped')


def read_items(events):
    """The deferred items of a log. ``events`` are the log's events as mappings, in log order; an event whose event_id
    an earlier one has is passed over. Returns a dict with three keys:

    items: item id to {'state': 'open', 'accepted_limit', 'closed' or 'dropped', 'opening': the deferred_item value of
    the record that opened it}. counts: the numbers of COUNTS (accepted_limits counts the accepted limits; every other
    number counts items opened as items). findings: a list of strings, one for each record that
    carries the key deferred_item and changes nothing.

    A record counts toward an item only when it is added by record.added, its event has no key fencing_token and the
    record checker finds nothing in it. The first opening of an id counts. The first drop, or the first closing whose
    evidence holds, after an opening as an item ends it. The evidence of a closing holds when exactly one event of the
    whole log has a record whose record_id it names, and that record has outcome pass, the closing record's commit and a
    class of EVIDENCE_SOURCES: its class is its writer's statement, and whether it concerns the item is not looked
    at."""
    seen, unique = set(), []
    for event in events:
        key = event.get('event_id')
        if key not in seen:
            seen.add(key)
            unique.append(event)
    held = {}
    for event in unique:
        payload = event.get('payload')
        if event.get('type') in records.RECORD_PAYLOAD_TYPES and isinstance(payload, dict):
            held.setdefault(str(payload.get('record_id')), []).append(payload)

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
        if action == 'closed':
            proof = held.get(value['evidence'], [])
            if not (len(proof) == 1 and proof[0].get('outcome') == 'pass' and proof[0].get('commit') == record['commit']
                    and proof[0].get('source_class') in EVIDENCE_SOURCES):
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
