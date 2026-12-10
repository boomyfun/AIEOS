"""The flow of deferred items over the accepted tasks of a log (task TASK-268, its wording by TASK-271 and TASK-273;
DEF-0158; specification 7 revision 29 section 3, "The flow limit"; specification 2 revision 30 section 7). One pure
function over the events of a log, a batch size and a limit. It reads no file, no clock and no environment, writes
nothing and appends nothing, and it imports only the item reader. `aieos status` calls it (through
status_flow), and `aieos approve` calls it the same way and prints only the exceeded line (task TASK-277).

An accepted task is a task id, a non-empty str, for which the log holds a ``decision.acceptance`` event whose payload
``next_task_state`` is 'ACCEPTED'; it is counted once, at its first such event. An event whose event_id is a str that
an earlier event has is passed over, as the item reader does. Batches are of ``batch`` accepted tasks in the log's
order. The count at a position is what ``deferred_items.read_items`` gives over the events up to and including it. The
rise of a batch is its end minus its start: the start is the number of open items at the last acceptance before the
batch (0 for the first batch); the end is the number of open items at the batch's last acceptance plus the number of
items that read as dropped there and did not read as dropped at the previous batch's last acceptance, counted as a set
of item ids, so that a drop never lowers the rise (for the first batch none did). The items are read over each prefix,
not from the records between two boundaries: an item that read as closed at the previous boundary and reads as dropped
at this one counts as a rise of 1, even when its drop record lies before that boundary, and an item whose closing's
evidence lies inside the batch and which is then dropped by a record that the item reader refuses adds nothing to the
end; and an item that read as closed at the previous boundary and reads as open at this one is in the number of open
items at this boundary and counts as a rise of 1 (a record of one of the four record payload types, refused by the
record checker or not, takes the record_id that its closing names as evidence, so that the evidence stops holding and
the reader gives the item as open again). The writers of the product that the writer search of TASK-273 read give the
records they write record_ids derived from their inputs (some from an event_id that their caller gives), except three
that take the record_id from their caller and check only that it is a non-empty string: claude_code.judge (which
returns the record for its caller to write), execution.execute (the record_id of the record that its check returns;
the default check derives it) and violation.record (the observation's record_id). Specification 2 section 6.2 says that
a record_id is unique, and some writers refuse a repeat, but the record checker and the log do not check it (records.py
:85), so a writer of the log can repeat the record_id of a closing's evidence: the case is a limit of specification 2
section 6.2. Only the last complete batch and the incomplete batch after it ("so far") are computed: at most three
prefixes are read."""

from aieos_bootstrap import deferred_items


def _int_in(value, low, high):
    return type(value) is int and low <= value <= high


def flow(events, batch, max_rise):
    """The flow of events: a dict with exactly the keys accepted_tasks (the number of accepted tasks), batch, max_rise,
    last_complete (None, or {'accepted_tasks', 'start', 'end', 'rise'} of the last complete batch), so_far (None, or the
    same keys for the acceptances after it) and exceeded (True only when last_complete's rise is greater than
    max_rise). Raises ValueError unless events is a list of dicts, batch an int from 1 to 1000 and max_rise an int from
    0 to 100000 (a bool is not an int)."""
    if type(events) is not list or not all(type(e) is dict for e in events):
        raise ValueError('events is not a list of dicts')
    if not _int_in(batch, 1, 1000):
        raise ValueError('batch is not an int from 1 to 1000')
    if not _int_in(max_rise, 0, 100000):
        raise ValueError('max_rise is not an int from 0 to 100000')
    seen, unique = set(), []
    for event in events:
        key = event.get('event_id')
        if isinstance(key, str):
            if key in seen:
                continue
            seen.add(key)
        unique.append(event)
    tasks, positions = set(), []
    for number, event in enumerate(unique):
        payload, task = event.get('payload'), event.get('task_id')
        if (event.get('type') == 'decision.acceptance' and isinstance(payload, dict)
                and payload.get('next_task_state') == 'ACCEPTED' and isinstance(task, str) and task
                and task not in tasks):
            tasks.add(task)
            positions.append(number)
    accepted = len(positions)
    cache = {}

    def at(count):
        """(open items, ids that read as dropped) over the prefix up to the count-th acceptance; (0, empty) for
        count 0."""
        if count == 0:
            return 0, frozenset()
        if count not in cache:
            read = deferred_items.read_items(unique[:positions[count - 1] + 1])
            cache[count] = (read['counts']['open'],
                            frozenset(i for i, v in read['items'].items() if v['state'] == 'dropped'))
        return cache[count]

    def window(first, last):
        start, before = at(first)
        end_open, dropped = at(last)
        end = end_open + len(dropped - before)
        return {'accepted_tasks': last - first, 'start': start, 'end': end, 'rise': end - start}

    complete, rest = divmod(accepted, batch)
    last_complete = window((complete - 1) * batch, complete * batch) if complete else None
    so_far = window(complete * batch, accepted) if rest else None
    return {'accepted_tasks': accepted, 'batch': batch, 'max_rise': max_rise, 'last_complete': last_complete,
            'so_far': so_far, 'exceeded': last_complete is not None and last_complete['rise'] > max_rise}
